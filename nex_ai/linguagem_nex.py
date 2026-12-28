"""Reconhecimento e explicação dos comandos da linguagem NEX."""

import re


class LinguagemNEX:
    """Analisa comandos conhecidos da linguagem NEX 0.1."""

    def analisar(self, comando):
        texto = comando.strip()

        if not texto:
            return None

        if texto.startswith("#"):
            return {
                "tipo": "comentario",
                "comando": texto,
                "explicacao": "Esta linha é um comentário e será ignorada pelo interpretador.",
            }

        guardar = re.fullmatch(
            r"guardar\s+(.+?)\s+em\s+([A-Za-z_][A-Za-z0-9_]*)",
            texto,
            re.IGNORECASE,
        )
        if guardar:
            valor, variavel = guardar.groups()
            return {
                "tipo": "guardar",
                "comando": texto,
                "explicacao": f"Este comando guarda o valor {valor} na variável {variavel}.",
            }

        operacao = re.fullmatch(
            r"(somar|subtrair|multiplicar|dividir)\s+(.+?)\s+com\s+(.+)",
            texto,
            re.IGNORECASE,
        )
        if operacao:
            nome, esquerda, direita = operacao.groups()
            explicacoes = {
                "somar": "soma",
                "subtrair": "subtrai",
                "multiplicar": "multiplica",
                "dividir": "divide",
            }
            verbo = explicacoes[nome.lower()]
            return {
                "tipo": nome.lower(),
                "comando": texto,
                "explicacao": (
                    f"Este comando {verbo} o valor de {esquerda} "
                    f"com o valor de {direita}. O resultado fica na variável resultado."
                ),
            }

        mostrar = re.fullmatch(r"mostrar\s+(.+)", texto, re.IGNORECASE)
        if mostrar:
            valor = mostrar.group(1)
            return {
                "tipo": "mostrar",
                "comando": texto,
                "explicacao": f"Este comando mostra o valor de {valor} na tela.",
            }

        return {
            "tipo": "desconhecido",
            "comando": texto,
            "explicacao": "Ainda não reconheço esse comando da linguagem NEX.",
        }

    def explicar(self, comando):
        """Retorna apenas a explicação de um comando."""
        resultado = self.analisar(comando)
        if resultado is None:
            return "Não há nenhum comando para explicar."
        return resultado["explicacao"]

    def explicar_programa(self, codigo):
        """Explica cada linha não vazia de um programa NEX, na ordem."""
        explicacoes = []

        for numero_linha, linha in enumerate(codigo.splitlines(), start=1):
            if not linha.strip():
                continue

            explicacao = self.explicar(linha)
            explicacoes.append(f"Linha {numero_linha}: {explicacao}")

        if not explicacoes:
            return "O programa está vazio."

        return "\\n".join(explicacoes)
