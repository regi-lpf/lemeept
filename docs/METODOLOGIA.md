# Metodologia da Bússola EPT

## População e unidade de análise

A Bússola descreve a produção do ProfEPT no Instituto Federal Catarinense, campus Blumenau. O levantamento parte da [listagem institucional de defesas](https://profept.ifc.edu.br/dissertacoes/), dos textos das dissertações e dos metadados do [eduCAPES](https://educapes.capes.gov.br/). A cobertura depende da disponibilidade e da qualidade dessas fontes. Os resultados não representam automaticamente a rede nacional.

A unidade é a defesa, identificada por um ID persistente. No ProfEPT, cada defesa corresponde a uma dissertação e um produto educacional. Um campo vazio indica uma lacuna a investigar. Por si só, não comprova ausência da produção. No manifesto, uma defesa com autoria e ano, mas sem URL da dissertação, conserva seu ID e recebe o estado técnico `CORROMPIDO` com URL vazia. Nesse caso, nenhum PDF foi baixado. Sem ano recuperável, o coletor emite um aviso para revisão da fonte.

O [contrato v4](CONTRATO_DADOS.md) exige o objeto de dissertação na publicação e permite produto nulo. Preservar uma entrada na coleta não a torna automaticamente apta à publicação. O modo exclusivo de dissertações atende outros acervos e não altera a regra do ProfEPT.

## Da fonte ao registro

1. O [coletor do IFC](../collectors/ifc_blumenau.py) relaciona autoria, orientação, ano e links. O manifesto registra a coleta e permite conferir a integridade do PDF pelo SHA-256.
2. A [extração determinística](../src/lemeept_extractor/stages/extract.py) reúne texto, metadados e indícios de classificação. Para o tipo de produto, a prioridade é a declaração na dissertação ou ficha, seguida dos metadados do eduCAPES e da inferência. Tipo e formato são campos distintos.
3. A [etapa interpretativa](../src/lemeept_extractor/stages/llm.py) combina instruções e trechos selecionados. Para examinar a base epistemológica, confronte seção, página e trecho com o documento original. A menção a um autor nas referências, isoladamente, não fundamenta a classificação.
4. Na [compilação](../src/lemeept_extractor/stages/compile.py), a decisão humana pode aprovar um valor ou manter a base nula. Nos dois casos, a revisão encerra a pendência e registra `curado_humano=true`. A confiança anterior permanece inalterada. Uma aprovação após abstenção registra a decisão do revisor e preserva a abstenção do modelo.

A confiança é uma categoria atribuída pelo modelo. Para avaliar sua qualidade, compare as previsões originais com decisões humanas independentes. A presença do selo de curadoria não mede concordância nem acurácia.

## Como interpretar os resultados

Os totais gerais descrevem o acervo publicado. No escopo Todas, o contador soma as dissertações do recorte aos produtos vinculados. Links repetidos não são deduplicados. A exportação inclui todas as páginas e mantém uma linha por defesa, mesmo quando a linha contém duas produções. No escopo Produtos entram apenas registros com produto vinculado.

O gráfico de cada filtro aplica os outros filtros e mantém disponíveis as alternativas da própria dimensão. No [acervo](../public/painel-ept-v4.json) gerado em 20/11/2026, selecionar 2024 e LP1 retorna 23 defesas, 46 produções e 23 linhas de CSV. O gráfico de linhas ainda mostra as 13 defesas de LP2 daquele ano. O gráfico anual mantém os demais anos de LP1.

## Limitações e reprodução do estudo

A data exibida corresponde à geração do JSON. Para reconstruir uma execução, recupere o manifesto, os hashes, os intermediários de extração, a versão do código, o modelo e sua configuração, o prompt exato e os registros anteriores e posteriores à curadoria. Consulte também o [relatório do acervo](RELATORIOS.md) e o [guia de manutenção](MANUTENCAO.md).

A versão histórica de 20/11/2026 contém 112 defesas e 224 produções contabilizadas. Há 38 bases com marca de curadoria humana. O fluxo anterior atribuía confiança alta na aprovação. O JSON publicado não permite reconstruir a confiança original desses casos. A correção vale para novas decisões e não altera retroativamente o acervo.

Para estudos comparativos, preserve a mesma amostra e documente as divergências por campo, as abstenções e o custo de chamadas e repetições. Mudanças de modelo, prompt ou formato de representação ficam para estudo próprio. Antes de usar um provedor externo, confira o conteúdo enviado, as regras institucionais e a autorização aplicável. Mantenha credenciais, PDFs e intermediários fora do repositório.

## Revisões manuais de baixa prioridade

Referência para a curadoria do acervo de 20/11/2026. Os casos abaixo permanecem na base. Não exigem mudança de esquema, deduplicação automática ou reprocessamento em lote.

| Registro | Evidência disponível | Conferência manual |
| --- | --- | --- |
| EPT-0096 e EPT-0101 | A listagem do IFC vincula as duas defesas ao [mesmo registro no eduCAPES](https://educapes.capes.gov.br/handle/capes/584995). O painel registra livro digital para EPT-0096 e vídeo para EPT-0101. O repositório identifica um vídeo. | Conferir a autoria e os apêndices das duas dissertações, localizar o produto de EPT-0096 e confirmar o vínculo de EPT-0101. Preservar os dois IDs. |
| EPT-0097 | Há abstenção na classificação da base epistemológica e evidência na introdução, p. 22. O caso consta no [CSV de revisão](../public/revisao_epistemologica_pendente.csv). | Ler a passagem no contexto e decidir entre aprovar uma base fundamentada ou manter o valor nulo. Preservar a confiança original. |

Ao resolver um caso, registrar ID, fonte consultada, data, decisão e justificativa no registro de manutenção. Se a evidência continuar insuficiente, manter a pendência. Mudanças no acervo dependem de autorização específica.
