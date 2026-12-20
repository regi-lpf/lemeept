# Manutenção do extractor e da Bússola EPT

O LEME precisa publicar dados que pesquisadores possam conferir e que outro mantenedor consiga atualizar. Este plano orienta a equipe voluntária do Portal. Os ciclos abaixo são propostas de trabalho. A revisão inicial da v0.4.1-beta deixou pendentes a execução completa dos testes e a conferência das proteções remotas e do WordPress.

## O que preservar

- Manter um repositório, com o [núcleo reutilizável](../src/lemeept_extractor) separado da coleta e da configuração do IFC. O [pacote](../pyproject.toml) inclui JS e CSS usados também por outras instituições.
- Preservar IDs, evidências, cache e decisões da curadoria conforme o [contrato v4](CONTRATO_DADOS.md). Distinguir ausência de produto, informação inconclusiva e falha de coleta.
- Manter o painel estático no GitHub Pages e a incorporação via Elementor. Testar classificação e contagem sem rede. Usar dados locais e respostas simuladas, sem expor credenciais, PDFs ou intermediários.
- Seguir a [auditoria](AUDITORIA_E_REFATORACAO.md) e adiar grandes refatorações. Introduzir interfaces, hooks, ferramentas de tipos ou novas suítes quando houver um problema concreto que os recursos atuais não resolvam.

## Plano em três ciclos

### 1. Coleta segura e publicação confiável

| Entrega | Como verificar |
| --- | --- |
| Reproduzir o ambiente pelo [README](../README.md) e pela [CI](../.github/workflows/ci.yml) | Registrar o que passa, falha ou fica sem execução antes de alterar o código. |
| Restabelecer a validação de certificados no [IFC](../collectors/ifc_blumenau.py) e no [eduCAPES](../src/lemeept_extractor/extractors/educapes.py) | Simular certificado inválido. A falha deve ser visível, sem nova tentativa insegura, gravação de resposta ou perda de cache válido. Investigar CA institucional apenas se necessário. |
| Fixar LF para `public/widget-elementor.html` | Em checkout limpo no Windows com `autocrlf=true` e no Linux, as duas verificações do bundle passam sem regeneração e detectam alteração real. |
| Conferir as proteções remotas e restringir o [Pages](../.github/workflows/pages.yml) à `main` | Verificar que uma branch de trabalho não publica, inclusive por disparo manual, e que falhas nos testes exigidos bloqueiam a integração. Preservar as verificações já feitas pelo Pages. |
| Revisar os testes de contagem existentes | Com duas defesas e um produto, limpar os filtros deve restaurar duas defesas e três produções. Cobrir também acervo vazio, defesas sem produto e filtro sem resultados. |

### 2. Confiabilidade científica e uso do painel

- Rastrear uma amostra da fonte ao painel. Conferir data de coleta, versão do extractor, evidência, extração determinística, modelo e configuração de LLM quando usados, correções humanas e pendências. Aproveitar registros existentes antes de propor novos campos.
- Rever com a curadoria os efeitos de mudanças de modelo ou prompt, custos de reprocessamento e regras institucionais para envio de documentos a terceiros.
- Aplicar filtros combinados e comparar indicadores, gráficos e exportação para o mesmo recorte. Conferir se o pesquisador encontra cobertura, data de atualização, fontes e metodologia. Verificar teclado, legibilidade e uso no celular.

**Aceite.** A curadoria consegue explicar a origem e as diferenças dos registros examinados. Os totais conferem com o recorte exportado. Lacunas de evidência e limitações de uso ficam explícitas.

### 3. Continuidade da operação

- Confirmar se `develop` atende a uma necessidade de homologação ou integração. Se dispensável, propor branches curtas a partir de `main` e PR direto para ela. Se mantida como destino de PRs, incluir essa branch na CI. Preservar o fluxo vigente até a decisão da equipe.
- Consolidar no guia existente como preparar o ambiente, localizar o último acervo, atualizar, revisar, publicar e restaurar. Indicar onde recuperar dados não versionados e quem administra os acessos, sem registrar segredos.

**Aceite.** Outro mantenedor consegue ensaiar uma atualização e a restauração da versão anterior em ambiente local, seguindo o guia sem ajuda do autor.

## Rotina de manutenção

Trabalhar em uma mudança por vez, em branch curta `codex/<assunto>`. Usar a issue ou o PR como registro único. Para ajuste simples, basta descrever a correção e a verificação. Para mudança funcional, registrar objetivo, resultado esperado, restrições e cenários de aceite. Guardar especificação duradoura para decisões estruturais, como uma migração do contrato.

Executar localmente as verificações relacionadas à mudança e deixar a cobertura ampla para a CI. Antes de integrar, revisar o diff, separar o volume gerado e registrar resultados, testes pulados e riscos.

| Mudança | Evidência mínima |
| --- | --- |
| Documentação | Links locais e ausência de erros de espaços no diff. |
| Coleta ou extração | Testes locais de sucesso, falha e repetição, preservando IDs e cache. |
| Acervo ou contrato | Validar o JSON v4, reconciliar totais e revisar diferenças com a curadoria. Para mudança de contrato, testar os consumidores e a compatibilidade com acervos anteriores. |
| Painel ou template | Editar fontes, regenerar artefatos afetados pelo [guia](../README.md) e verificar o cenário alterado no navegador, incluindo a incorporação quando aplicável. |
| Distribuição do extractor | Rever versão e changelog, conferir conteúdo do wheel e testar a CLI em ambiente isolado. Atualizar o painel ou o acervo dispensa uma nova release do pacote. |

Após publicar, conferir Pages e WordPress em tela grande e no celular, incluindo totais, filtros e exportação. Em caso de regressão, reverter por PR fontes, dados e gerados ao último conjunto saudável. Restaurar o bloco do Elementor se houve edição manual e repetir a conferência.
