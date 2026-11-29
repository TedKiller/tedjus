import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp-servers" / "precedentes-oficiais-br"))
sys.path.insert(0, str(ROOT / "scripts"))

import server as mcp_srv
import memory_store
import task_manager
import ics_helper


CORE_SKILLS = [
    "advocacia-geral-estrategia",
    "agenda-calendarios",
    "base-precedentes-reais",
    "bots-automacao",
    "design-criacao-web",
    "gestao-tarefas-prazos",
    "memoria-aprendizado-continuo",
    "redator-pecas-juridicas",
]


class TestEcosystem(unittest.TestCase):
    def test_manifests_and_all_183_skills_valid(self):
        for rel in (
            "plugin.json",
            "manifest.json",
            ".mcp.json",
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
            "config/mcp_config.template.json",
            "config/claude_desktop_config.template.json",
        ):
            data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict)
        self.assertTrue((ROOT / "LICENSE").is_file())
        self.assertTrue((ROOT / "LICENSE-APACHE-2.0").is_file())
        self.assertTrue((ROOT / ".env.example").is_file())

        found = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
        self.assertEqual(len(found), 183)
        for core_name in CORE_SKILLS:
            self.assertIn(core_name, found)

        agents = list((ROOT / "agents").glob("*.md"))
        self.assertEqual(len(agents), 10)
        profiles = [p for p in (ROOT / "profiles").iterdir() if p.is_file() or p.is_dir()]
        self.assertEqual(len(profiles), 12)

        for name in found:
            sk_text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", sk_text, re.S)
            self.assertIsNotNone(m, f"Frontmatter ausente em {name}")
            fm = m.group(1)
            self.assertIn("name:", fm)
            self.assertIn("description:", fm)

    def test_cnj_mod97_validation_and_official_links(self):
        # Construir um CNJ válido determinístico para TJSP (J=8, TR=26)
        base_body = "0001234" + "2024" + "8" + "26" + "0100" + "00"
        dd = f"{98 - (int(base_body) % 97):02d}"
        valid_cnj = f"0001234-{dd}.2024.8.26.0100"
        res_ok = mcp_srv.validate_cnj_number(valid_cnj)
        self.assertTrue(res_ok["valido"])
        self.assertEqual(res_ok["alias_datajud"], "tjsp")

        bad_dd = f"{(int(dd) + 1) % 97:02d}"
        res_bad = mcp_srv.validate_cnj_number(f"0001234-{bad_dd}.2024.8.26.0100")
        self.assertFalse(res_bad["valido"])

        # DataJud sem DATAJUD_API_KEY deve sinalizar claramente sem inventar dados
        old_key = os.environ.pop("DATAJUD_API_KEY", None)
        try:
            dj = mcp_srv.tool_consultar_datajud_processo({"numero_cnj": valid_cnj})
            self.assertEqual(dj["status"], "INDISPONIVEL_SEM_CHAVE_DATAJUD")
        finally:
            if old_key is not None:
                os.environ["DATAJUD_API_KEY"] = old_key

        links = mcp_srv.tool_gerar_links_oficiais_tribunais({"termo": "dano moral"})
        self.assertEqual(links["status"], "OK")
        self.assertIn("https://scon.stj.jus.br/", links["links"]["STJ_Jurisprudencia_Manual"])
        self.assertEqual(mcp_srv._strip_html("EXECU&Ccedil;&Atilde;O <b>Real</b>"), "EXECUÇÃO Real")

    def test_mcp_stdio_handshake_and_tools_list(self):
        reqs = "\n".join([
            json.dumps({
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}},
            }),
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
            json.dumps({
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "validar_numero_cnj_e_citacao", "arguments": {"url_fonte": "https://jurisprudencia.stf.jus.br/x", "trecho_citado": "Ementa..."}},
            }),
        ]) + "\n"
        proc = subprocess.Popen(
            [sys.executable, str(ROOT / "mcp-servers" / "precedentes-oficiais-br" / "server.py")],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        out, err = proc.communicate(input=reqs.encode("utf-8"), timeout=15)
        self.assertEqual(proc.returncode, 0, err.decode("utf-8", "ignore"))
        objs = [json.loads(l) for l in out.decode("utf-8").splitlines() if l.strip().startswith("{")]
        self.assertEqual(objs[0]["result"]["serverInfo"]["name"], "precedentes-oficiais-br")
        tool_names = [t["name"] for t in objs[1]["result"]["tools"]]
        self.assertIn("buscar_lexml_sru", tool_names)
        self.assertIn("consultar_datajud_processo", tool_names)
        call_payload = json.loads(objs[2]["result"]["content"][0]["text"])
        self.assertEqual(call_payload["veredito"], "APTO_PARA_CITACAO_CONFERIDA")

    def test_memory_tasks_deadlines_and_ics(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_dir = os.environ.get("TEDJUS_DATA_DIR")
            os.environ["TEDJUS_DATA_DIR"] = tmp
            try:
                m = memory_store.add_memory("aprendizado", "Regra CPC", "Contar dias uteis conforme art. 219", ["cpc"], 0.9)
                self.assertTrue(m["id"])
                found = memory_store.list_memories(query="219")
                self.assertEqual(len(found), 1)

                t = task_manager.add_task("Protocolar Recurso", "P0", "2026-12-10")
                self.assertEqual(t["status"], "PENDENTE")
                task_manager.update_status(t["id"], "CONCLUIDA")
                dl = task_manager.compute_deadline("2026-11-27", 5, "CPC_DIAS_UTEIS")
                self.assertEqual(dl["data_fatal"], "2026-12-04")

                ics_path = ics_helper.generate_ics("Audiência Teste", "2026-12-10T14:00:00", 45, "Sala PJe")
                ics_txt = ics_path.read_text(encoding="utf-8")
                self.assertIn("BEGIN:VCALENDAR", ics_txt)
                self.assertIn("SUMMARY:Audiência Teste", ics_txt)
            finally:
                if old_dir is None:
                    os.environ.pop("TEDJUS_DATA_DIR", None)
                else:
                    os.environ["TEDJUS_DATA_DIR"] = old_dir


if __name__ == "__main__":
    unittest.main()
