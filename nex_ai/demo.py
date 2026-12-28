"""Executa o NEX Core em modo de conversa no terminal."""

from .core import NEXCore


def main():
    nucleo = NEXCore()
    print("NEX AI — protótipo experimental. Digite 'sair' para encerrar.")

    while True:
        try:
            entrada = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nNEX: Até a próxima!")
            break

        if entrada.lower() in {"sair", "encerrar", "exit", "quit"}:
            print("NEX: Até a próxima!")
            break

        resultado = nucleo.processar(entrada)
        print(f"NEX [{resultado.intencao}]: {resultado.mensagem}")


if __name__ == "__main__":
    main()
