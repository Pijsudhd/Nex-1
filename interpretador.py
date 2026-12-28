"""Interpretador inicial da linguagem NEX."""
import re


class InterpretadorNEX:
    def __init__(self):
        self.variaveis = {}
        self.resultado = None

    def _obter_valor(self, texto):
        texto = texto.strip()

        if texto in self.variaveis:
            return self.variaveis[texto]

        if texto == "resultado" and self.resultado is not None:
            return self.resultado

        if (texto.startswith('"') and texto.endswith('"')) or (
            texto.startswith("'") and texto.endswith("'")
        ):
            return texto[1:-1]

        try:
            return int(texto)
        except ValueError:
            pass

        try:
            return float(texto)
        except ValueError:
            raise ValueError(f"Valor ou variável não encontrado: {texto}")

    def executar(self, codigo):
        for numero_linha, linha in enumerate(codigo.splitlines(), start=1):
            comando = linha.strip()

            if not comando or comando.startswith("#"):
                continue

            try:
                self._executar_linha(comando)
            except (ValueError, ZeroDivisionError) as erro:
                raise type(erro)(f"Linha {numero_linha}: {erro}") from erro

    def _executar_linha(self, comando):
        guardar = re.fullmatch(r"guardar\s+(.+?)\s+em\s+([A-Za-z_][A-Za-z0-9_]*)", comando, re.IGNORECASE)
        if guardar:
            valor = self._obter_valor(guardar.group(1))
            nome = guardar.group(2)
            self.variaveis[nome] = valor
            return

        operacao = re.fullmatch(
            r"(somar|subtrair|multiplicar|dividir)\s+(.+?)\s+com\s+(.+)",
            comando,
            re.IGNORECASE,
        )
        if operacao:
            nome_operacao, esquerda, direita = operacao.groups()
            a = self._obter_valor(esquerda)
            b = self._obter_valor(direita)

            if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
                raise ValueError("As operações matemáticas precisam de números.")

            nome_operacao = nome_operacao.lower()
            if nome_operacao == "somar":
                self.resultado = a + b
            elif nome_operacao == "subtrair":
                self.resultado = a - b
            elif nome_operacao == "multiplicar":
                self.resultado = a * b
            elif nome_operacao == "dividir":
                if b == 0:
                    raise ZeroDivisionError("Não é possível dividir por zero.")
                self.resultado = a / b
            return

        mostrar = re.fullmatch(r"mostrar\s+(.+)", comando, re.IGNORECASE)
        if mostrar:
            valor = self._obter_valor(mostrar.group(1))
            print(valor)
            return

        raise ValueError(f"Comando não reconhecido: {comando}")
