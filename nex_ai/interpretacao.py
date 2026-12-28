"""Interpretação inicial de linguagem para a NEX.

Usa normalização e padrões explícitos; ainda não é um modelo neural.
"""
import re
import unicodedata


def normalizar(texto: str) -> str:
    """Padroniza caixa, acentos e espaços."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(
        caractere for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )
    return re.sub(r"\s+", " ", texto).strip()


class InterpretadorLinguagem:
    """Reconhece variações simples de algumas intenções."""

    PADROES = {
        "saudacao": (
            r"\b(oi|ola|eai|e ae|e ai|opa|bom dia|boa tarde|boa noite)\b",
        ),
        "identidade": (
            r"\b(quem e voce|o que e voce|qual seu nome|como voce se chama)\b",
        ),
        "ajuda": (
            r"\b(ajuda|me ajude|quais comandos|como funciona|o que posso fazer)\b",
        ),
    }

    def detectar_intencao(self, texto: str) -> tuple[str, float]:
        texto = normalizar(texto)
        for intencao, padroes in self.PADROES.items():
            if any(re.search(padrao, texto) for padrao in padroes):
                return intencao, 0.95
        return "desconhecida", 0.20

    def extrair_assunto(self, texto: str) -> str | None:
        texto = normalizar(texto)
        padroes = (
            r"^(?:o que voce sabe sobre|me fale sobre|fale sobre|me diga sobre|explique)\s+(.+?)\??$",
        )
        for padrao in padroes:
            resultado = re.match(padrao, texto)
            if resultado:
                assunto = resultado.group(1).strip(" .?!")
                assunto = re.sub(r"^(?:a|o|as|os|um|uma)\s+", "", assunto)
                return assunto or None
        return None
