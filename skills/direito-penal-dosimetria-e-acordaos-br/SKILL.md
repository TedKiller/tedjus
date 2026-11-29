---
name: direito-penal-dosimetria-e-acordaos-br
description: >-
  Especialista em Direito Penal Brasileiro, Processo Penal, Dosimetria Trifásica da Pena
  (arts. 59, 61–68 do CP, regime inicial art. 33 e substituição art. 44) e Análise Estruturada
  de Acórdãos e Votos Colegiados (Relatório, Voto Condutor, Voto Vencido e Voto-Vista).
  Conectada obrigatoriamente às bases reais via servidores MCP `leis` (leis-mcp), `garimpo`
  (garimpo-mcp) e `juridico-brasil` (DataJud/CNJ) para evitar alucinação normativa ou
  jurisprudencial. Dispare quando o usuário pedir análise ou cálculo de dosimetria penal,
  revisão de sentença/acórdão criminal, identificação de atenuantes/agravantes/causas de
  aumento e diminuição, análise de votos vencedores vs. vencidos, cabimento de embargos
  infringentes (art. 609, parágrafo único, CPP), habeas corpus ou prequestionamento no STJ/STF.
---

# Direito Penal, Dosimetria Trifásica & Análise de Votos/Acórdãos (BR)

## Regra Zero — Ancoragem Obrigatória em Bases Reais (Zero Alucinação)

Antes de afirmar qualquer redação de artigo de lei, fração legal ou ementa de precedente:
1. **Legislação literal (`leis` MCP):** consulte o texto vigente no `leis-mcp` (`CP`, `CPP`, `LEP` - Lei 7.210/84, `Lei 11.343/2006`, `Lei 8.072/1990`) e verifique avisos de revogação ou alteração legislativa.
2. **Jurisprudência, Votos e Súmulas (`garimpo` MCP):** pesquise precedentes no STJ, STF e TJs/TRFs via `garimpo` (`busca_direta`, `conferir_acordao_citado`) e, quando houver inteiro teor disponível, confira literalmente a seção (`ementa`, `voto`, `voto vencido`). **Nunca cite acórdão ou súmula de memória sem verificar.**
3. **Andamento e Prazos (`juridico-brasil` MCP):** use `buscar_processo_por_numero` e `listar_movimentacoes` no DataJud/CNJ para situar a fase processual e `calcular_proximo_prazo` para prazos recursais penais (observando a contagem específica do CPP vs. CPC).

---

## Fluxo 1 — Auditoria e Cálculo de Dosimetria Penal (Sistema Trifásico — Art. 68 CP)

Para sentenças condenatórias, alegações finais defensivas, apelações criminais ou revisões criminais, audite **cada crime isoladamente** nesta ordem estrita:

### 1ª Fase — Pena-Base (Art. 59 do CP)
Verifique fundamentação concreta (vedada fórmula genérica ou elemento ínsito ao tipo penal) em cada uma das **8 circunstâncias judiciais**:
1. **Culpabilidade** (juízo de reprovabilidade superior ao normal do tipo; não confundir com dolo normal).
2. **Antecedentes** (somente condenações definitivas anteriores não configuradoras de reincidência — respeitar **Súmula 444/STJ**: inquéritos e ações em curso não exasperam pena-base).
3. **Conduta social** e **4. Personalidade do agente** (exigem dados concretos nos autos; vedada valoração negativa presumida).
5. **Motivos**, **6. Circunstâncias** e **7. Consequências do crime** (extrapolação do resultado típico).
8. **Comportamento da vítima** (nunca agrava; se contribuiu, atenua ou neutraliza).

- **Fração usual na jurisprudência do STJ:** verificar critério proporcional sobre a pena mínima/abstrata ou intervalo entre mínima e máxima (1/6 ou 1/8 por vetorial negativa, conforme entendimento consolidado da Corte — validar caso concreto no `garimpo`).

### 2ª Fase — Pena Intermediária (Agravantes e Atenuantes — Arts. 61 a 66 CP)
- **Regra intransponível (Súmula 231/STJ):** a incidência de circunstância atenuante **não pode conduzir à redução da pena abaixo do mínimo legal**.
- **Proibição de bis in idem (Súmula 241/STJ):** a reincidência penal não pode ser considerada como circunstância agravante e, simultaneamente, como circunstância judicial.
- **Confissão espontânea (Súmula 545/STJ):** quando utilizada para fundamentar a condenação, atenua a pena (mesmo que parcial, qualificada ou retratada em juízo).
- **Concurso entre agravantes e atenuantes (Art. 67 CP):** verificar preponderância (motivos determinantes, personalidade e reincidência — atenção à compensação entre confissão espontânea e reincidência simples na jurisprudência do STJ vs. multirreincidência).
- **Menoridade relativa (< 21 anos na data do fato) / Senilidade (> 70 anos na sentença):** art. 65, I, CP — sempre verificar datas no processo.

### 3ª Fase — Pena Definitiva (Causas de Aumento e Diminuição)
- Aplicar frações sobre a pena intermediária (ex.: tentativa art. 14, II CP; tráfico privilegiado art. 33 §4º Lei 11.343/06; continuidade delitiva art. 71 CP; concurso formal art. 70 CP; concurso material art. 69 CP com soma após dosimetria individual).
- Validar **Súmula 443/STJ** (aumento acima do mínimo no roubo circunstanciado exige fundamentação concreta além do número de majorantes).

### Regime Inicial, Substituição e Detração
- **Regime inicial (Art. 33, §§2º e 3º, CP + Súmulas 440/STJ e 269/STJ + Súmulas 718 e 719/STF):** gravidade abstrata do delito não justifica regime mais gravoso (verificar patamar de 4 anos / 8 anos e primariedade).
- **Detração penal (Art. 387, §2º, CPP):** computar tempo de prisão provisória para definição do regime inicial.
- **Substituição por PRD (Art. 44 CP) e Sursis (Art. 77 CP):** checar requisitos objetivos (<= 4 anos, sem violência/grave ameaça) e subjetivos.

**Formato obrigatório da entrega em Dosimetria:**
1. Quadro comparativo fase a fase (`Sentença / Acórdão` × `Auditoria Técnica` × `Vício / Teses de Redução`).
2. Cálculo exato em **anos, meses e dias** + conversão em dias-multa.
3. Lista de dispositivos verificados no `leis` MCP e precedentes reais conferidos no `garimpo` MCP.

---

## Fluxo 2 — Análise Estruturada de Acórdãos e Votos (Vencedor, Vencido e Vista)

Quando o usuário enviar um acórdão completo ou resultado recuperado pelo `garimpo`:
1. **Cabeçalho Verificável:** Tribunal, Câmara/Turma, Relator, Data de Julgamento, Placar (unanimidade vs. maioria) e URL/recibo oficial.
2. **Decomposição por Voto:**
   - **Relatório:** síntese fática e delimitação dos pedidos recursais.
   - **Voto Condutor (Vencedor):** *ratio decidendi*, normas aplicadas, precedentes invocados e eventual *obiter dictum*.
   - **Voto(s) Vencido(s) / Divergente(s):** ponto exato da divergência (preliminar, mérito, dosimetria, regime), fundamentação jurídica autônoma e se favorece o réu.
   - **Voto-Vista / Ressalva de Entendimento:** pontos em que houve convergência apenas na conclusão.
3. **Estratégia Recursal Derivada da Votação:**
   - **Embargos Infringentes / de Nulidade (Art. 609, parágrafo único, CPP — prazo 10 dias):** cabíveis quando houver voto vencido **favorável ao réu** em decisão não unânime de 2ª instância em apelação ou RESE — delimitar a tese estrita à matéria da divergência.
   - **Embargos de Declaração (Art. 619 CPP / 1.022 CPC):** omissões sobre teses levantadas no voto vencido ou necessidade de prequestionamento explícito.
   - **Prequestionamento para STJ / STF:** checar Súmula 211/STJ e Súmula 7/STJ / Súmula 279/STF.
