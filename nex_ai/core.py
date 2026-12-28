"""Primeiro núcleo experimental da NEX AI.

Esta versão usa regras simples como detector provisório de intenções.
Ela NÃO é uma rede neural ainda. A arquitetura permite trocar o detector
por um modelo neural próprio sem reescrever o restante do núcleo.
"""

from dataclasses import dataclass
import re
import unicodedata
from typing import Protocol


@dataclass
class ResultadoNEX:
    """Resposta estruturada produzida pelo núcleo."""

    mensagem: str
    intencao: str
    confianca: float


class DetectorIntencao(Protocol):
    """Interface que um futuro detector neural deverá implementar."""

    def detectar(self, texto: str) -> tuple[str, float]:
        ...


def normalizar(texto: str) -> str:
    """Padroniza texto para facilitar a identificação de intenções."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(
        caractere for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )
    return re.sub(r"\s+", " ", texto).strip()


class DetectorBasico:
    """Detector temporário baseado em padrões; será substituído gradualmente."""

    def detectar(self, texto: str) -> tuple[str, float]:
        texto = normalizar(texto)

        if re.search(r"\b(oi|ola|eai|e ae|bom dia|boa tarde|boa noite)\b", texto):
            return "saudacao", 0.95
        if re.search(r"\b(quem e voce|o que e voce|qual seu nome)\b", texto):
            return "identidade", 0.95
        if re.search(r"\b(ajuda|comandos|como funciona)\b", texto):
            return "ajuda", 0.90
        return "desconhecida", 0.20


class NEXCore:
    """Orquestra a interpretação inicial e a resposta da NEX AI."""

    def __init__(self, detector: DetectorIntencao | None = None):
        self.detector = detector or DetectorBasico()

    def processar(self, entrada: str) -> ResultadoNEX:
        if not isinstance(entrada, str):
            raise TypeError("A entrada precisa ser um texto.")

        if not entrada.strip():
            return ResultadoNEX(
                mensagem="Não recebi uma mensagem. Pode escrever algo?",
                intencao="entrada_vazia",
                confianca=1.0,
            )

        intencao, confianca = self.detector.detectar(entrada)
        respostas = {
            "saudacao": "Olá! Eu sou a NEX, uma inteligência artificial experimental em desenvolvimento.",
            "identidade": "Sou a NEX AI. Ainda estou no meu primeiro protótipo e vou evoluir aos poucos.",
            "ajuda": "Ainda estou aprendendo. Por enquanto, consigo reconhecer saudações, perguntas sobre minha identidade e pedidos básicos de ajuda.",
            "desconhecida": "Ainda não sei responder a isso. Minha capacidade de compreensão está em desenvolvimento.",
        }

        mensagem = respostas.get(
            intencao,
            "Não consegui identificar essa intenção. Ainda estou em desenvolvimento.",
        )
        return ResultadoNEX(
            mensagem=mensagem,
            intencao=intencao,
            confianca=max(0.0, min(1.0, float(confianca))),
        )
