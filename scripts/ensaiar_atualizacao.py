"""Exercita compilação e restauração em diretório temporário, sem coleta."""

import re
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from lemeept_extractor.models import PainelEptV4Output  # noqa: E402
from lemeept_extractor.stages.compile import compilar_pipeline_v4  # noqa: E402

ARQUIVO = "painel-ept-v4.json"


def conferir(pasta: Path, ids: set[str]) -> None:
    dados = PainelEptV4Output.model_validate_json((pasta / ARQUIVO).read_bytes())
    producoes = len(ids) + sum(item.produto is not None for item in dados.defesas)
    if (
        {item.id for item in dados.defesas} != ids
        or len(dados.defesas) != len(ids)
        or dados.total_defesas != len(ids)
        or dados.total_producoes != producoes
    ):
        raise ValueError("IDs ou totais divergentes na cópia de ensaio")
    print(f"Defesas = {len(ids)}, produções = {producoes}")


def inventario(pasta: Path) -> dict[Path, bytes]:
    return {p.relative_to(pasta): p.read_bytes() for p in pasta.rglob("*") if p.is_file()}


def main() -> None:
    acervo = PainelEptV4Output.model_validate_json((RAIZ / "public" / ARQUIVO).read_bytes())
    if len(acervo.defesas) < 2:
        raise ValueError("O ensaio precisa de duas defesas distintas.")
    with TemporaryDirectory(prefix="leme-ensaio-") as tmp:
        trabalho = Path(tmp) / "trabalho"
        copia = Path(tmp) / "anterior"
        registros = trabalho / "records"
        saida = trabalho / "public"
        registros.mkdir(parents=True)
        ids = set()
        # Incluir uma pendência, se houver, para testar também o ciclo do CSV.
        amostra = sorted(acervo.defesas, key=lambda d: d.dissertacao.base_epistemologica.revisao_pendente)
        for numero, defesa in enumerate((amostra[0], amostra[-1]), start=1):
            if not re.fullmatch(r"EPT-[0-9]+", defesa.id):
                raise ValueError("ID inválido na amostra")
            destino = registros / f"{defesa.id}.json"
            destino.write_text(defesa.model_dump_json(), encoding="utf-8")
            ids.add(defesa.id)
            if len(ids) != numero:
                raise ValueError("ID repetido na amostra")
            compilar_pipeline_v4(records_dir=registros, output_dir=saida)
            conferir(saida, ids)
            if numero == 1:
                shutil.copytree(trabalho, copia)

        # Trocar o conjunto inteiro evita sobras da segunda compilação.
        trabalho.rename(Path(tmp) / "atualizado")
        shutil.copytree(copia, trabalho)
        conferir(saida, {amostra[0].id})
        if inventario(trabalho) != inventario(copia):
            raise ValueError("A restauração diverge do backup")
        print("OK: registros e saídas restaurados byte a byte.")


if __name__ == "__main__":
    main()
