"""Ponto de entrada da linguagem NEX 0.1."""
import sys
from pathlib import Path

from interpretador import InterpretadorNEX


def main():
    if len(sys.argv) != 2:
        print("Uso: python principal.py arquivo.nex")
        raise SystemExit(1)

    caminho = Path(sys.argv[1])
    if not caminho.is_file():
        print(f"Erro: arquivo não encontrado: {caminho}")
        raise SystemExit(1)

    codigo = caminho.read_text(encoding="utf-8")
    interpretador = InterpretadorNEX()

    try:
        interpretador.executar(codigo)
    except (ValueError, ZeroDivisionError) as erro:
        print(f"Erro NEX: {erro}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
