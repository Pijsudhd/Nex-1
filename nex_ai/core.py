"""Primeiro núcleo experimental da NEX AI, agora com memória persistente.

O detector ainda usa regras simples. A memória só registra algo quando
a pessoa usa explicitamente "lembre-se de que ...".
"""

from dataclasses import dataclass
import re
import unicodedata
from typing import Protocol

from .memoria import MemoriaNEX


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
    """Detector temporário baseado em padrões."""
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
    """Orquestra a interpretação inicial e consulta a memória persistente."""

    def __init__(self, detector: DetectorIntencao | None = None, memoria=None):
        self.detector = detector or DetectorBasico()
        self.memoria = memoria or MemoriaNEX()

    def processar(self, entrada: str) -> ResultadoNEX:
        if not isinstance(entrada, str):
            raise TypeError("A entrada precisa ser um texto.")

        texto = entrada.strip()
        if not texto:
            return ResultadoNEX(
                mensagem="Não recebi uma mensagem. Pode escrever algo?",
                intencao="entrada_vazia",
                confianca=1.0,
            )

        normalizada = normalizar(texto)

        # Guardar memória é uma ação explícita, nunca automática.
        lembranca = re.match(r"^(?:lembre-se de que|lembre que|guarde que)\s+(.+)$", texto, re.IGNORECASE)
        if lembranca:
            conteudo = lembranca.group(1).strip()
            if not conteudo:
                return ResultadoNEX("O que você quer que eu guarde?", "memoria_vazia", 1.0)
            identificador = self.memoria.lembrar(conteudo)
            return ResultadoNEX(
                f"Vou guardar isso na minha memória. Identificador: {identificador}",
                "guardar_memoria",
                1.0,
            )

        if re.search(r"\b(o que voce lembra|o que voce sabe sobre mim|mostre sua memoria|mostrar memoria|listar memorias)\b", normalizada):
            lembrancas = self.memoria.listar()
            if not lembrancas:
                mensagem = "Minha memória ainda está vazia."
            else:
                linhas = ["Estas são as informações que guardei:"]
                for item in lembrancas:
                    linhas.append(f"- {item['conteudo']} (ID: {item['id']})")
                mensagem = "\n".join(linhas)
            return ResultadoNEX(mensagem, "consultar_memoria", 1.0)

        apagar = re.match(r"^(?:esqueca|apague|remova) (?:a lembranca )?([a-f0-9]{32})$", normalizada)
        if apagar:
            removida = self.memoria.esquecer(apagar.group(1))
            mensagem = "Informação removida da memória." if removida else "Não encontrei uma lembrança com esse identificador."
            return ResultadoNEX(mensagem, "esquecer_memoria", 1.0)

        if re.search(r"\b(esqueca essa informacao|esqueca isso|apague essa informacao)\b", normalizada):
            return ResultadoNEX(
                "Para não apagar a lembrança errada, diga 'esqueça' seguido do ID que aparece quando consulto minha memória.",
                "confirmar_esquecimento",
                1.0,
            )

        intencao, confianca = self.detector.detectar(texto)
        respostas = {
            "saudacao": "Olá! Eu sou a NEX, uma inteligência artificial experimental em desenvolvimento.",
            "identidade": "Sou a NEX AI. Ainda estou no meu primeiro protótipo e vou evoluir aos poucos.",
            "ajuda": "Você pode conversar comigo, dizer 'lembre-se de que ...', perguntar 'o que você lembra?' ou apagar uma lembrança usando seu ID.",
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
