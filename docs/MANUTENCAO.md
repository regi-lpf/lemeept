# Manutenção do extractor e da Bússola EPT

Este é o **guia canônico de manutenção** do extractor e da Bússola EPT. O [README](../README.md) descreve a instalação e os comandos. A [CI](../.github/workflows/ci.yml) define os ambientes automatizados. Registre resultados de cada execução no PR ou na issue e mantenha aqui os procedimentos reutilizáveis.

## Como coordenar cada ciclo

1. Confirme o ciclo e a modalidade. Se o ciclo não estiver definido, apresente a sequência abaixo e aguarde a escolha. Em revisão, limite-se à análise. Em implementação, faça apenas as alterações autorizadas.
2. Abra um subagente com **contexto novo** para cada ciclo autorizado, sem herdar a conversa do anterior. Use o agente de manutenção e testes no ciclo 1, o de dados e painel no 2 e o de documentação e operação no 3. Informe a modalidade, o objetivo, o commit de partida, o estado local, as restrições e o registro da etapa anterior. Peça que leia este guia na versão em análise e siga as entregas e os aceites do ciclo.
3. Antes de editar, registre a linha de base. Preserve o trabalho local, aproveite os testes existentes e trate cada correção em um commit separado. Revise o diff e os resultados de cada etapa antes da próxima.
4. Peça ao agente evidências por critério, arquivos alterados, testes executados ou pulados e pendências. A coordenação confere os resultados e entrega um resumo único com riscos, validações humanas ou externas e próxima ação. Deixe em aberto todo aceite sem evidência. Se houver vários ciclos autorizados, conclua a revisão de um antes de iniciar o seguinte.
5. Respeite o alcance da autorização. Enviar a branch e abrir um PR em rascunho não autoriza integrar, publicar, alterar proteções, excluir branches nem enviar documentos a provedores.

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
| Fixar LF para `public/widget-elementor.html` | Em checkout limpo no Windows com `autocrlf=true` e no Linux, as duas verificações do bundle devem passar sem regeneração. A detecção de alteração real pode ser ensaiada localmente em uma cópia descartável. |
| Restringir o [Pages](../.github/workflows/pages.yml) à `main` | Confirmar que apenas a `main` pode publicar, inclusive por disparo manual. Preservar as verificações já feitas pelo Pages. |
| Revisar os testes de contagem existentes | Com duas defesas e um produto, limpar os filtros deve restaurar duas defesas e três produções. Cobrir também acervo vazio, defesas sem produto e filtro sem resultados. |

#### Procedimento de verificação do ciclo 1

**1. Ambiente e linha de base.** Registre branch, SHA, alterações locais e versões de Python e uv. Compare com a matriz da CI. Use um ambiente isolado por versão. Para a suíte completa, execute na raiz do repositório em Bash:

```bash
git status --short --branch
git rev-parse HEAD
uv --version
uv sync --frozen --no-install-project --group dev
uv run --no-sync python --version
uv run --no-sync playwright install chromium
uvx ruff check --select F,E9,E402,B src/ collectors/ scripts/ tests/
PYTHONPATH=src uv run --no-sync python -m compileall -q src collectors scripts tests
LEMEEPT_REQUIRE_SMOKE=1 PYTHONPATH=src uv run --no-sync python -m unittest discover -s tests -v
```

Em PowerShell, use uma sessão dedicada. Substitua os prefixos de ambiente das duas últimas linhas por:

```powershell
$env:PYTHONPATH = 'src'
$env:LEMEEPT_REQUIRE_SMOKE = '1'
uv run --no-sync python -m compileall -q src collectors scripts tests
uv run --no-sync python -m unittest discover -s tests -v
```

Anote resultados, erros, testes pulados e códigos de saída antes e depois da correção. Na CI, o job sem dependências de desenvolvimento pode pular Playwright. Confirme o job obrigatório de navegador separadamente. Verifique também o contrato v4, o conteúdo do wheel e a CLI isolada conforme a CI.

**2. Coleta e isolamento.** Em [test_lemeept.py](../tests/test_lemeept.py), simule certificado inválido na API do IFC, no PDF e no eduCAPES. Confira erro observável, ausência de tentativa insegura e de gravação, manifesto preservado e reutilização do cache após sucesso. Para repetir apenas esses casos, use `uv run --no-sync python -m unittest tests.test_lemeept -k certificado -v` com `PYTHONPATH=src`.

Se o erro ocorrer ao construir um cliente de LLM com o ambiente vazio, confira o traceback. No Windows, retirar `SystemRoot` pode impedir a criação do contexto SSL. Simule o construtor do SDK no módulo que o usa, antes de instanciar o cliente. Rode novamente em processo novo, sem pré-inicializar SSL, desativar certificados ou chamar provedores.

**3. Widget.** Em checkouts limpos do mesmo commit no Windows com `core.autocrlf=true` e em Linux, confira os cinco caminhos do [.gitattributes](../.gitattributes) e execute sem regenerar:

```bash
git ls-files --eol frontend public/*.html src/lemeept_extractor/templates/frontend/loader-elementor.template.html
uv run --no-sync python scripts/build_frontend.py --check --emit-loader
uv run --no-sync python scripts/build_frontend.py --from-template --check --emit-loader
```

Os caminhos com `eol=lf` devem mostrar `i/lf` e `w/lf`. Em uma cópia descartável, acrescente um comentário HTML ao widget e repita os dois comandos. Ambos devem detectar a divergência. Registre o sistema e os resultados. Basta realizar esse teste negativo em um ambiente local.

**4. Publicação e integração.** Confira os gatilhos, as condições de branch em `verify` e `deploy`, a dependência entre eles e as verificações do Pages. Consulte em modo de leitura as branches permitidas no ambiente `github-pages`. A política de bloqueio de merge por falha da CI fica fora do aceite deste ciclo. Não dispare um deploy para testar. Quando autorizado, envie somente a branch de trabalho, abra PR em rascunho para `main` e acompanhe os jobs Linux do SHA enviado. Registre links e resultados no PR.

**5. Contagens.** Nos [testes do navegador](../tests/test_frontend_smoke.py), use dados simulados e leia o contador de resultados no escopo Todas. Com duas defesas e um produto, confira 2 defesas e 3 produções, depois 1 e 2 no recorte com produto, 0 e 0 em busca sem resultado e 2 e 3 ao limpar. Verifique os cartões e a disponibilidade da exportação. Confira também o acervo vazio, duas defesas sem produto e a incorporação local pelo loader. A conferência visual pode ser feita localmente ou manualmente durante o desenvolvimento. Registre as telas e os comportamentos conferidos no PR, sem exigir comparação visual automatizada na CI.

### 2. Confiabilidade científica e uso do painel

- Rastrear uma amostra da fonte ao painel. Conferir data de coleta, versão do extractor, evidência, extração determinística, modelo e configuração de LLM quando usados, correções humanas e pendências. Aproveitar registros existentes antes de propor novos campos.
- Rever com a curadoria os efeitos de mudanças de modelo ou prompt, custos de reprocessamento e regras institucionais para envio de documentos a terceiros.
- Aplicar filtros combinados e comparar indicadores, gráficos e exportação para o mesmo recorte. Conferir se o pesquisador encontra cobertura, data de atualização, fontes e metodologia. Verificar teclado, legibilidade e uso no celular.

**Aceite.** A curadoria consegue explicar a origem e as diferenças dos registros examinados. Os totais conferem com o recorte exportado. Lacunas de evidência e limitações de uso ficam explícitas.

### 3. Continuidade da operação

- Manter a `main` como única branch permanente e usar uma branch curta por mudança, com PR direto para a `main`.
- Consolidar no guia existente como preparar o ambiente, localizar o último acervo, atualizar, revisar, publicar e restaurar. Indicar onde recuperar dados não versionados e quem administra os acessos, sem registrar segredos.

**Aceite.** Outro mantenedor consegue ensaiar uma atualização e a restauração da versão anterior em ambiente local, seguindo o guia sem ajuda do autor.

#### Fluxo de branches

A equipe confirmou que não há homologação externa dependente de `develop`. A branch foi descontinuada após a integração dos ciclos [#12](https://github.com/regi-lpf/lemeept/pull/12), [#13](https://github.com/regi-lpf/lemeept/pull/13) e [#14](https://github.com/regi-lpf/lemeept/pull/14). Seu histórico permanece na `main`.

1. Confira `git status --short --branch` e preserve qualquer trabalho local. Com a árvore limpa, execute `git switch main`, `git fetch origin --prune` e `git merge --ff-only origin/main`. Confirme que `git rev-list --left-right --count main...origin/main` retorna dois zeros. Se houver divergência, investigue antes de continuar.
2. Crie a branch com `git switch -c codex/assunto`, substituindo `assunto` pela mudança. Faça commits separados, execute os testes relacionados e confira `git diff --check origin/main...HEAD`.
3. Quando autorizado, envie a branch com `git push -u origin HEAD` e abra um PR em rascunho para `main`. Revise o diff e os resultados da CI do último commit. Registre também a validação visual local ou manual quando aplicável.
4. Com autorização de integração, use merge commit. Acompanhe a CI e o Pages do SHA integrado e confira a Bússola no WordPress. Volte à `main` e repita a sincronização do primeiro passo.
5. Antes da limpeza, confirme que não há PR dependente e que as pontas local e remota da branch constam em `git branch -a --merged main`. Se houver commits exclusivos, preserve a branch. Com autorização para excluir, remova a branch remota e a local com `git push origin --delete codex/assunto` e `git branch -d codex/assunto`. Confira a sincronização e o estado final com `git status --short --branch`.

#### Ensaio independente sem publicação

1. Na raiz do repositório, confira `git status --short --branch` e `git rev-parse HEAD`. Anote o estado inicial. Use Python 3.12 ou 3.14. Se não houver ambiente preparado, execute `uv sync --frozen --no-install-project --group dev`. A instalação pode exigir internet. O ensaio em si dispensa rede, Chromium, credenciais, PDFs e serviços de IA.
2. Com o [acervo versionado](../public/painel-ept-v4.json) disponível, execute `uv run --no-sync python scripts/ensaiar_atualizacao.py`. Com a virtualenv já instalada, também é possível usar `.venv\Scripts\python.exe scripts/ensaiar_atualizacao.py` no PowerShell ou `.venv/bin/python scripts/ensaiar_atualizacao.py` no Linux.
3. O [ensaio](../scripts/ensaiar_atualizacao.py) valida o JSON v4 e usa somente um diretório temporário. Compila uma defesa, guarda uma cópia de registros e saídas, inclui outra defesa e recompila. Prioriza uma pendência na segunda etapa quando possível. Depois restaura a primeira cópia em diretório vazio, confere IDs e totais e compara os arquivos byte a byte, inclusive a presença ou ausência do CSV.
4. Com o acervo de 20/11/2026, espere um percurso de 1 defesa e 2 produções para 2 e 4, retornando a 1 e 2. Exija saída zero e a mensagem de restauração bem-sucedida. Repita `git status --short --branch` e confirme que o estado não mudou. Registre no relatório o SHA, o sistema, a versão do Python e o resultado. Se falhar, pare antes de qualquer operação real e investigue a primeira divergência.

O ensaio comprova compilação e retorno local da amostra. A recuperação do arquivo institucional completo exige o backup privado correspondente.

#### Atualização de uma instância real

1. **Localize a referência saudável.** Consulte o último deploy bem-sucedido do Pages e valide a versão com a equipe. Confira o SHA com `git log -1 -- public/painel-ept-v4.json` na cópia correspondente. O último commit do JSON pode ser anterior ao deploy. Registre ambos, o campo `gerado_em`, os totais e as pendências. Preserve uma cópia da versão íntegra antes de começar.
2. **Recupere os dados privados.** Na máquina de operação, localize `data/stage1_manifest.json`, `data/cache_educapes/`, `data/stage2_payloads/`, `data/records/` e `pdf/dissertacoes/`. Solicite ao responsável pela coleta a cópia restrita do mesmo lote, incluindo o CSV de curadoria se houver decisões ainda não compiladas. Compare IDs e hashes dos PDFs com o manifesto. O Git guarda a saída pública e não recupera esses originais. Não reconstrua o histórico de curadoria pelo JSON público.
3. **Confirme os acessos.** Solicite acesso ao repositório e Pages à administração do repositório, ao Elementor à administração do Portal LEME e aos arquivos e decisões à equipe de coleta e curadoria. A equipe precisa confirmar os titulares, seus substitutos e o endereço do backup em registro institucional restrito. Esses dados não estão comprovados no repositório. Se faltar um insumo, suspenda a atualização real. Mantenha credenciais fora do Git e dos relatórios.
4. **Trabalhe em cópia isolada.** Preserve o lote anterior em local restrito. Siga a [operação do IFC](../README.md#3-operação-local-da-instância-de-referência-leme--ifc-blumenau) em ambiente com o projeto instalado. Execute coleta autorizada e extração, investigue falhas no manifesto e confira as diferenças por ID. Para atualizar somente dados determinísticos de registros existentes, use `uv run lemeept-extractor llm --sync-deterministico`. Novas inferências dependem da autorização institucional. Não force sobrescrita de curados.
5. **Compile e revise.** Confira o CSV antes de `uv run lemeept-extractor compile`. A compilação aplica decisões aos registros e substitui ou remove o CSV. Compare o conjunto de IDs, os totais, as mudanças por campo e as pendências com o lote anterior e a curadoria. Execute as verificações do ciclo 1 e confira o recorte e o CSV conforme a [metodologia](METODOLOGIA.md). Se houve alteração de fontes do painel, regenere os artefatos correspondentes. Verifique o diff e exclua do envio dados privados e arquivos temporários.
6. **Publique somente com autorização.** Registre as evidências no PR. A integração na `main` pode acionar automaticamente o Pages e atualizar o WordPress. Siga a rotina abaixo para verificar o resultado. Guarde o novo lote privado validado associado ao SHA da publicação.

#### Restauração da instância

Interrompa novas atualizações e preserve o lote com falha para diagnóstico. Recupere o SHA saudável em uma cópia separada, por exemplo com `git worktree add --detach ../leme-recuperacao SHA_SAUDAVEL`, substituindo o identificador pelo SHA registrado. Recupere o backup privado correspondente em diretórios vazios. Não misture registros de lotes diferentes. Confira hashes, IDs, totais, decisões e saídas antes de retomar a coleta. Para restaurar o site, use os artefatos versionados daquele SHA e revise a reversão em PR próprio. Recompilar pode mudar a data de geração. A restauração remota também depende de autorização.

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

A [Bússola EPT no WordPress](https://lemept.com.br/bussola-ept/) usa o loader do Elementor para carregar o widget hospedado no GitHub Pages. Quando o Pages publica uma atualização do painel ou dos dados, o WordPress a recebe automaticamente. A rotina não exige reeditar o bloco. Após uma publicação autorizada, a equipe pode conferir manualmente a página pública no computador e no celular, incluindo totais, filtros e exportação. Em caso de regressão, reverter por PR fontes, dados e gerados ao último conjunto saudável. Restaurar o bloco do Elementor se houve edição manual e repetir a conferência.
