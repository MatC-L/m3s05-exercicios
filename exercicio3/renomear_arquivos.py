import os
from pathlib import Path

PASTA_EXERCICIO = Path(__file__).parent
PASTA_ALVO = PASTA_EXERCICIO / "pasta_teste"


def gerar_novo_nome(nome_arquivo: str) -> str:
    caminho = Path(nome_arquivo)
    nome_base = caminho.stem.lower().replace(" ", "_")
    while "__" in nome_base:
        nome_base = nome_base.replace("__", "_")
    return f"{nome_base}{caminho.suffix.lower()}"


def renomear_arquivos(pasta: Path) -> list[tuple[str, str]]:
    if not pasta.is_dir():
        raise FileNotFoundError(f"Pasta nao encontrada: {pasta}")

    renomeacoes = []

    for nome in sorted(os.listdir(pasta)):
        origem = pasta / nome
        if not origem.is_file():
            continue

        novo_nome = gerar_novo_nome(nome)
        if novo_nome == nome:
            continue

        destino = pasta / novo_nome
        if destino.exists():
            print(f"Pulando (destino ja existe): {nome} -> {novo_nome}")
            continue

        os.rename(origem, destino)
        renomeacoes.append((nome, novo_nome))
        print(f"Renomeado: {nome} -> {novo_nome}")

    return renomeacoes


if __name__ == "__main__":
    print(f"Pasta alvo: {PASTA_ALVO}")
    print("-" * 40)

    alterados = renomear_arquivos(PASTA_ALVO)

    print("-" * 40)
    print(f"Total renomeado: {len(alterados)}")
