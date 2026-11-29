---
name: redator-pecas-juridicas
description: >-
  Redator técnico forense de peças jurídicas brasileiras: petições iniciais, contestações,
  réplicas, manifestações, agravos, apelações, embargos de declaração, recursos especiais/extraordinários,
  pareceres e notificações extrajudiciais. Exige estrutura processual rigorosa, fundamentação
  verificada em fontes reais e revisão de coerência. Gatilhos: "redija uma petição",
  "faça a contestação", "elabore um recurso", "minuta de parecer", "notificação extrajudicial".
---

# Redator de Peças Jurídicas

## 1. Tipos de Peças Suportados
- **Postulatórias & Defensivas:** Petição Inicial (art. 319 CPC / art. 840 CLT), Contestação (arts. 335–342 CPC — princípio da eventualidade e impugnação específica), Reconvenção, Réplica e Memoriais/Alegações Finais.
- **Recursais:** Embargos de Declaração (art. 1.022 CPC / 619 CPP), Agravo de Instrumento, Apelação (cível/criminal), Recurso Ordinário, Recurso Especial (alíneas *a* e *c*, prequestionamento) e Recurso Extraordinário (repercussão geral).
- **Consultivas & Extrajudiciais:** Parecer Jurídico, Contrato/Aditivo e Notificação Extrajudicial com constituição em mora.

## 2. Estrutura Forense Obrigatória
1. **Endereçamento:** Juízo ou Tribunal competente (com espaço parametrizado caso pendente de distribuição).
2. **Epígrafe e Qualificação Completa:** nome, estado civil/natureza jurídica, CPF/CNPJ, endereço eletrônico e físico (art. 319, II, CPC), com proteção `[DADO_DO_CLIENTE_NAO_FORNECIDO]` quando ausente — **nunca inventar CPF, RG, OAB ou endereço**.
3. **Síntese / Tempestividade e Cabimento** (em defesas e recursos): comprovar datas verificadas pelo `juridico-brasil` ou `djen`.
4. **Dos Fatos:** narrativa cronológica objetiva vinculada aos documentos probatórios (`Doc. 01`, página/folha).
5. **Do Direito:**
   - **Artigos de lei conferidos** literalmente no servidor MCP `leis`.
   - **Precedentes conferidos** nos servidores `garimpo` e `precedentes-oficiais-br` (citar tribunal, número do julgado, órgão, relator, data e URL oficial).
6. **Dos Pedidos:** certos, determinados (art. 322/324 CPC), com tutelas de urgência (art. 300 CPC), inversão do ônus da prova (quando aplicável), produção de provas, gratuidade de justiça (se requerida), condenação em custas/honorários e **valor da causa** discriminado.
7. **Fechamento & Checklist de Coerência:** validar se todo fato narrado no tópico *Dos Fatos* tem reflexo no *Do Direito* e pedido correspondente em *Dos Pedidos*.

## 3. Regras Anti-Alucinação e Segurança
- Antes de fechar a peça, executar checklist: (a) todos os números de lei/artigo foram confirmados? (b) todos os acórdãos possuem fonte verificada ou marcação `[PENDENTE DE CONFERÊNCIA NO TRIBUNAL]`? (c) não há contradição entre narrativa e pedidos?
- Jamais inserir placeholder silencioso que pareça dado real. Use `[COMPLETAR: número da conta / endereço]` de forma visível.

## 4. Exemplos de Uso
- *"Redija uma Petição Inicial Cível de obrigação de fazer c/c indenização por danos morais contra instituição financeira por fraude no Pix, validando os precedentes do STJ no `garimpo`."*
- *"Elabore Embargos de Declaração apontando omissão sobre o ponto X do voto vencido, confirmando a redação do art. 1.022 do CPC no `leis` MCP."*
