# Bússola EPT e lemeept-extractor

A **[Bússola EPT](https://lemept.com.br/bussola-ept/)** reúne as dissertações e os produtos educacionais do ProfEPT no Instituto Federal Catarinense, campus Blumenau. O LEME mantém o painel e o **[lemeept-extractor](src/lemeept_extractor)**, pacote Python que outras instituições podem usar para organizar seus acervos.

## Consultar o acervo

O [acervo gerado em 20/11/2026](public/painel-ept-v4.json) cobre o período de 2020 a 2026 e contabiliza **112 defesas e 224 produções**. Cada defesa do ProfEPT corresponde a uma dissertação e um produto educacional. O painel conta os vínculos registrados, inclusive quando duas defesas apontam para o mesmo endereço.

Para reproduzir um recorte, selecione **Todas**, ano **2024** e linha **LP1**. O contador mostra 23 defesas e 46 produções. O CSV inclui as 23 defesas, uma por linha, mesmo que a primeira página exiba apenas 12 cartões. Os gráficos mantêm as alternativas da própria categoria para facilitar a troca de filtros.

Consulte [Metodologia](docs/METODOLOGIA.md) para interpretar as evidências, a confiança das classificações e as pendências de revisão manual.

## Onde começar

| Objetivo | Referência |
| --- | --- |
| Preparar uma atualização ou restaurar o acervo | [Guia canônico de manutenção](docs/MANUTENCAO.md) |
| Entender a coleta e o processamento | [Arquitetura](docs/ARQUITETURA.md) e [documentação técnica](docs/DOCUMENTACAO_TECNICA.md) |
| Consultar campos, taxonomias e regras de evidência | [Contrato de dados v4](docs/CONTRATO_DADOS.md) |
| Examinar resultados e limitações | [Relatórios](docs/RELATORIOS.md) e [auditoria](docs/AUDITORIA_E_REFATORACAO.md) |
| Identificar mudanças por versão | [Changelog](CHANGELOG.md) |

## 1. Executar localmente

Use Python 3.12 ou superior e `uv`. Na raiz do repositório, prepare o ambiente e execute o [ensaio de atualização e restauração](scripts/ensaiar_atualizacao.py).

```bash
uv sync --frozen --group dev
uv run --no-sync python scripts/ensaiar_atualizacao.py
```

Após a instalação, o ensaio funciona sem rede, PDFs ou credenciais. Ele compila uma amostra em diretório temporário, inclui uma segunda defesa e restaura os arquivos anteriores byte a byte. Com o acervo de referência, os totais passam de 1 defesa e 2 produções para 2 e 4, depois retornam a 1 e 2.

Para visualizar o painel, execute o comando abaixo e abra [a prévia local](http://127.0.0.1:8000/). Encerre o servidor com Ctrl+C.

```bash
uv run --no-sync python -m http.server 8000 --bind 127.0.0.1
```

## 2. Usar o extrator em outra instituição

Em um ambiente virtual ativo, instale o pacote a partir da raiz deste repositório com `python -m pip install .` ou instale o wheel gerado por `uv build`. Execute os próximos passos em um diretório próprio da instituição.

Crie um arquivo `lemeept.toml`. Adapte os nomes e a URL à hospedagem do seu painel. A [configuração do IFC](lemeept.toml) também exemplifica o uso de catálogos institucionais.

```toml
[instituicao]
nome = "Instituto Federal Exemplo (IFE)"
campus = "Campus Central"
sigla = "IFE"
somente_dissertacoes = false

[frontend]
titulo = "Painel Bibliométrico – IFE"
eyebrow = "PROFEPT IFE"
titulo_graficos = "Panorama da Produção"
json_url = "https://exemplo.github.io/painel/public/painel-ept-v4.json"
```

| Comando | Função | Saída principal |
| --- | --- | --- |
| `lemeept-extractor ingest --csv acervos.csv` | Identifica as defesas e verifica os PDFs locais ou remotos | `data/stage1_manifest.json` |
| `lemeept-extractor extract` | Extrai texto e metadados, consulta o eduCAPES e reutiliza o cache por SHA-256 | `data/stage2_payloads/` |
| `lemeept-extractor llm` | Classifica os registros com o modelo configurado | `data/records/` |
| `lemeept-extractor compile` | Aplica decisões da curadoria e valida o contrato v4 | `public/painel-ept-v4.json` |
| `lemeept-extractor build-frontend --emit-site` | Gera o site e os artefatos do Elementor | `index.html`, `frontend/` e `public/` |

Para um programa sem produtos educacionais, configure `somente_dissertacoes = true`. Se os documentos estiverem em uma pasta, use `lemeept-extractor ingest --pdfs-dir ./meus_pdfs --somente-dissertacoes` no lugar da ingestão por CSV.

Antes de executar `llm`, configure o provedor e confira quais trechos serão transmitidos. O envio a terceiros requer autorização institucional. Guarde credenciais fora do repositório.

## 3. Operação Local da Instância de Referência (LEME / IFC Blumenau)

Para uma atualização real, siga o [guia de manutenção](docs/MANUTENCAO.md). Recupere o último lote privado e guarde uma cópia antes de começar. O Git não inclui os PDFs, o manifesto, o cache ou os registros individuais. Se precisar de um arquivo `.env`, use `.env.dev` como referência e preserve qualquer configuração existente.

O [coletor do IFC](collectors/ifc_blumenau.py) substitui a etapa `ingest`. Na cópia de trabalho, execute uma etapa por vez e confira o manifesto antes da extração.

```bash
uv run python collectors/ifc_blumenau.py
uv run lemeept-extractor extract
```

- **Registros existentes.** Use `uv run lemeept-extractor llm --sync-deterministico` para sincronizar campos determinísticos sem nova inferência. Esse comando não classifica novas defesas.
- **Novas classificações.** Com o provedor autorizado, execute `uv run lemeept-extractor llm`. Para investigar um caso, use `--id EPT-0001` em `extract` ou `llm`. A extração aceita `--forcar`. A inferência exige `--sobrescrever` para substituir registros existentes e também `--forcar-curados` para os já revisados.
- **Curadoria.** Se houver [pendências](public/revisao_epistemologica_pendente.csv), preserve o formato CSV em UTF-8 com BOM e o separador `;`. Para aprovar uma base, marque `APROVADO` em `status_curadoria` e preencha `base_epistemologica_aprovada`. Para confirmar que a base deve permanecer vazia, marque `MANTER_NULO`. Ambas as decisões registram `curado_humano` e preservam a confiança original.
- **Compilação.** Execute `uv run lemeept-extractor compile`. O comando aplica as decisões aos registros, gera o JSON e reescreve o CSV ou o remove quando não restam pendências. Compare IDs, totais e diferenças com a curadoria antes de integrar.

## 4. Painel e Elementor

Edite o [template HTML](src/lemeept_extractor/templates/frontend/index.template.html), os [estilos](frontend/styles.css), o [JavaScript](frontend/app.js) ou a seção `[frontend]` de [lemeept.toml](lemeept.toml). Para regenerar o site completo, use `uv run python scripts/build_frontend.py --emit-site`. Revise o diff dos arquivos gerados e preserve os finais de linha definidos em [.gitattributes](.gitattributes).

O [GitHub Pages](.github/workflows/pages.yml) publica a partir de `main`. Na instalação inicial do WordPress, cole o [loader](public/loader-elementor.html) no widget **HTML** do Elementor. Ele carrega o [widget](public/widget-elementor.html) hospedado no Pages. As atualizações rotineiras chegam automaticamente à Bússola.

## 5. Verificação e manutenção

Com o ambiente da seção 1, execute em Bash. O [guia de manutenção](docs/MANUTENCAO.md) inclui os comandos equivalentes para PowerShell.

```bash
uv run --no-sync playwright install chromium
uvx ruff check --select F,E9,E402,B src/ collectors/ scripts/ tests/
PYTHONPATH=src uv run --no-sync python -m compileall -q src collectors scripts tests
LEMEEPT_REQUIRE_SMOKE=1 PYTHONPATH=src uv run --no-sync python -m unittest discover -s tests -v
uv run --no-sync python scripts/build_frontend.py --check --emit-loader
uv run --no-sync python scripts/build_frontend.py --from-template --check --emit-loader
```

A `main` é a única branch permanente. Abra uma branch curta `codex/<assunto>` e encaminhe o PR diretamente à `main`. A [CI](.github/workflows/ci.yml) valida Python 3.12 e 3.14, o contrato v4, o painel em Chromium e a distribuição do pacote. Para gerar o wheel e a distribuição de fontes localmente, execute `uv build`.

## 6. Citação e licença

Para citar o projeto em trabalhos acadêmicos, consulte [CITATION.cff](CITATION.cff). O código é distribuído sob a [licença MIT](LICENSE).
