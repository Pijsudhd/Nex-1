"""Primeira rede neural didática da NEX.

É uma MLP pequena, treinada localmente com exemplos rotulados.
Não é um modelo de linguagem geral.
"""
import json
import math
import random
import re
from pathlib import Path

from .interpretacao import normalizar


EXEMPLOS_INICIAIS = [
    ("oi", "saudacao"),
    ("olá", "saudacao"),
    ("e aí", "saudacao"),
    ("bom dia", "saudacao"),
    ("boa tarde", "saudacao"),
    ("opa tudo bem", "saudacao"),
    ("quem é você", "identidade"),
    ("qual é seu nome", "identidade"),
    ("como você se chama", "identidade"),
    ("o que é você", "identidade"),
    ("me fale sobre você", "identidade"),
    ("quem está falando", "identidade"),
    ("me ajuda", "ajuda"),
    ("preciso de ajuda", "ajuda"),
    ("quais são os comandos", "ajuda"),
    ("como funciona", "ajuda"),
    ("o que posso fazer", "ajuda"),
    ("pode me ajudar", "ajuda"),
]


def _tokens(texto: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", normalizar(texto))


class RedeNeuralNEX:
    """Rede neural feed-forward com uma camada oculta e saída softmax."""

    def __init__(self, tamanho_oculto: int = 12, semente: int = 42):
        self.tamanho_oculto = tamanho_oculto
        self.semente = semente
        self.vocabulario: list[str] = []
        self.classes: list[str] = []
        self.pesos_entrada: list[list[float]] = []
        self.vies_oculto: list[float] = []
        self.pesos_saida: list[list[float]] = []
        self.vies_saida: list[float] = []
        self.treinada = False

    def _vetorizar(self, texto: str) -> list[float]:
        palavras = set(_tokens(texto))
        return [1.0 if palavra in palavras else 0.0 for palavra in self.vocabulario]

    @staticmethod
    def _softmax(valores: list[float]) -> list[float]:
        maior = max(valores)
        exp = [math.exp(max(-60.0, min(60.0, v - maior))) for v in valores]
        total = sum(exp)
        return [v / total for v in exp]

    def _frente(self, entrada: list[float]):
        ocultos = []
        for j in range(self.tamanho_oculto):
            soma = self.vies_oculto[j]
            for i, valor in enumerate(entrada):
                soma += valor * self.pesos_entrada[i][j]
            ocultos.append(math.tanh(soma))

        saidas = []
        for k in range(len(self.classes)):
            soma = self.vies_saida[k]
            for j, valor in enumerate(ocultos):
                soma += valor * self.pesos_saida[j][k]
            saidas.append(soma)
        return ocultos, self._softmax(saidas)

    def treinar(self, exemplos=None, epocas: int = 700, taxa_aprendizado: float = 0.08):
        """Treina com pares (frase, classe)."""
        exemplos = list(exemplos or EXEMPLOS_INICIAIS)
        if not exemplos:
            raise ValueError("É necessário fornecer exemplos de treinamento.")
        if epocas < 1 or taxa_aprendizado <= 0:
            raise ValueError("Épocas e taxa de aprendizado precisam ser positivas.")

        preparados = []
        for frase, classe in exemplos:
            if not isinstance(frase, str) or not frase.strip() or not classe:
                raise ValueError("Cada exemplo precisa de uma frase e uma classe.")
            preparados.append((frase, str(classe)))

        self.vocabulario = sorted({token for frase, _ in preparados for token in _tokens(frase)})
        self.classes = sorted({classe for _, classe in preparados})
        if not self.vocabulario or len(self.classes) < 2:
            raise ValueError("O treinamento precisa de palavras e pelo menos duas classes.")

        rng = random.Random(self.semente)
        escala_entrada = math.sqrt(2 / max(1, len(self.vocabulario)))
        escala_saida = math.sqrt(2 / self.tamanho_oculto)
        self.pesos_entrada = [
            [rng.uniform(-escala_entrada, escala_entrada) for _ in range(self.tamanho_oculto)]
            for _ in self.vocabulario
        ]
        self.vies_oculto = [0.0] * self.tamanho_oculto
        self.pesos_saida = [
            [rng.uniform(-escala_saida, escala_saida) for _ in self.classes]
            for _ in range(self.tamanho_oculto)
        ]
        self.vies_saida = [0.0] * len(self.classes)

        dados = [(self._vetorizar(frase), self.classes.index(classe)) for frase, classe in preparados]
        for epoca in range(epocas):
            rng.shuffle(dados)
            fator = taxa_aprendizado / (1.0 + epoca / max(1, epocas * 2))
            for entrada, alvo in dados:
                ocultos, probabilidades = self._frente(entrada)
                erro_saida = probabilidades[:]
                erro_saida[alvo] -= 1.0

                grad_saida = [
                    [ocultos[j] * erro_saida[k] for k in range(len(self.classes))]
                    for j in range(self.tamanho_oculto)
                ]
                grad_oculto = []
                for j, valor in enumerate(ocultos):
                    erro = sum(self.pesos_saida[j][k] * erro_saida[k] for k in range(len(self.classes)))
                    grad_oculto.append(erro * (1.0 - valor * valor))

                for j in range(self.tamanho_oculto):
                    for k in range(len(self.classes)):
                        self.pesos_saida[j][k] -= fator * grad_saida[j][k]
                for k in range(len(self.classes)):
                    self.vies_saida[k] -= fator * erro_saida[k]

                for i, valor in enumerate(entrada):
                    if valor:
                        for j in range(self.tamanho_oculto):
                            self.pesos_entrada[i][j] -= fator * valor * grad_oculto[j]
                for j in range(self.tamanho_oculto):
                    self.vies_oculto[j] -= fator * grad_oculto[j]

        self.treinada = True
        return self

    def prever(self, texto: str) -> tuple[str, float]:
        if not self.treinada:
            raise RuntimeError("A rede ainda não foi treinada.")
        entrada = self._vetorizar(texto)
        if not any(entrada):
            return "desconhecida", 0.0
        _, probabilidades = self._frente(entrada)
        indice = max(range(len(probabilidades)), key=probabilidades.__getitem__)
        return self.classes[indice], probabilidades[indice]

    def salvar(self, caminho):
        if not self.treinada:
            raise RuntimeError("Treine a rede antes de salvá-la.")
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)
        dados = {
            "tamanho_oculto": self.tamanho_oculto,
            "semente": self.semente,
            "vocabulario": self.vocabulario,
            "classes": self.classes,
            "pesos_entrada": self.pesos_entrada,
            "vies_oculto": self.vies_oculto,
            "pesos_saida": self.pesos_saida,
            "vies_saida": self.vies_saida,
        }
        temporario = destino.with_suffix(destino.suffix + ".tmp")
        temporario.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
        temporario.replace(destino)

    @classmethod
    def carregar(cls, caminho):
        origem = Path(caminho)
        if not origem.exists():
            raise FileNotFoundError(f"Arquivo da rede não encontrado: {origem}")
        dados = json.loads(origem.read_text(encoding="utf-8"))
        rede = cls(dados["tamanho_oculto"], dados["semente"])
        rede.vocabulario = dados["vocabulario"]
        rede.classes = dados["classes"]
        rede.pesos_entrada = dados["pesos_entrada"]
        rede.vies_oculto = dados["vies_oculto"]
        rede.pesos_saida = dados["pesos_saida"]
        rede.vies_saida = dados["vies_saida"]
        rede.treinada = True
        return rede


class DetectorNeural:
    """Adaptador para usar a rede no contrato de detector da NEX."""

    def __init__(self, rede: RedeNeuralNEX):
        self.rede = rede

    def detectar(self, texto: str) -> tuple[str, float]:
        return self.rede.prever(texto)


def criar_rede_padrao(epocas: int = 700) -> RedeNeuralNEX:
    return RedeNeuralNEX().treinar(EXEMPLOS_INICIAIS, epocas=epocas)
