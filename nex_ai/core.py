"""Núcleo experimental da NEX AI com rede neural, memória e conhecimento.

A rede neural classifica intenções simples. O interpretador baseado em regras
continua disponível como alternativa quando a classificação neural é incerta.
Conhecimentos e lembranças são adicionados explicitamente.
"""

from dataclasses import dataclass
import random
import re
from typing import Protocol

from .memoria import MemoriaNEX
from .conhecimento import BaseConhecimentoNEX
from .interpretacao import InterpretadorLinguagem, normalizar
from .rede_neural import DetectorNeural, criar_rede_padrao
from .aprendizado import AprendizadoNEX


@dataclass
class ResultadoNEX:
    """Resposta estruturada produzida pelo núcleo."""
    mensagem: str
    intencao: str
    confianca: float


class DetectorIntencao(Protocol):
    """Interface usada pelos detectores de intenção."""
    def detectar(self, texto: str) -> tuple[str, float]:
        ...


class DetectorBasico:
    """Detector alternativo baseado em regras explícitas."""
    def __init__(self):
        self.interpretador = InterpretadorLinguagem()

    def detectar(self, texto: str) -> tuple[str, float]:
        return self.interpretador.detectar_intencao(texto)


class DetectorHibrido:
    """Prioriza a rede neural e recorre às regras se a previsão for incerta."""

    LIMIAR_CONFIANCA = 0.70

    def __init__(
        self,
        detector_neural=None,
        detector_alternativo=None,
        caminho_aprendizado="dados/exemplos_intencoes.json",
    ):
        self.neural = detector_neural or DetectorNeural(criar_rede_padrao())
        self.alternativo = detector_alternativo or DetectorBasico()
        self.aprendizado = (
            AprendizadoNEX(self.neural.rede, caminho_aprendizado)
            if hasattr(self.neural, "rede")
            else None
        )

    def aprender_intencao(self, frase: str, intencao: str) -> int:
        """Adiciona um exemplo e retreina a rede neural."""
        if self.aprendizado is None:
            raise RuntimeError("O detector atual não permite treinamento.")
        return self.aprendizado.adicionar_exemplo(frase, intencao)

    def detectar(self, texto: str) -> tuple[str, float]:
        intencao, confianca = self.neural.detectar(texto)
        if (
            intencao != "desconhecida"
            and confianca >= self.LIMIAR_CONFIANCA
        ):
            return intencao, confianca
        return self.alternativo.detectar(texto)


class NEXCore:
    """Coordena detector, memória pessoal e base de conhecimento."""

    def __init__(
        self,
        detector: DetectorIntencao | None = None,
        memoria=None,
        conhecimento=None,
    ):
        self.detector = detector if detector is not None else DetectorHibrido()
        self.memoria = memoria if memoria is not None else MemoriaNEX()
        self.conhecimento = (
            conhecimento if conhecimento is not None else BaseConhecimentoNEX()
        )
        self._ultima_resposta_por_intencao = {}

    def aprender_intencao(self, frase: str, intencao: str) -> ResultadoNEX:
        """Ensina uma frase como exemplo de uma intenção e salva o aprendizado."""
        if not hasattr(self.detector, "aprender_intencao"):
            raise RuntimeError("O detector configurado não permite aprendizado.")
        total = self.detector.aprender_intencao(frase, intencao)
        return ResultadoNEX(
            mensagem=(
                f"Exemplo aprendido! A intenção '{intencao}' foi registrada. "
                f"Total de exemplos: {total}."
            ),
            intencao="aprender_intencao",
            confianca=1.0,
        )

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

        # Adicionar conhecimento é uma ação explícita.
        aprender = re.match(
            r"^(?:aprenda que|aprenda|registre como conhecimento que)\s+(.+)$",
            texto,
            re.IGNORECASE,
        )
        if aprender:
            conteudo = aprender.group(1).strip()
            if not conteudo:
                return ResultadoNEX(
                    "O que você quer que eu aprenda?",
                    "conhecimento_vazio",
                    1.0,
                )
            identificador = self.conhecimento.adicionar(conteudo)
            return ResultadoNEX(
                f"Conhecimento salvo. Identificador: {identificador}",
                "adicionar_conhecimento",
                1.0,
            )

        assunto = InterpretadorLinguagem().extrair_assunto(normalizada)
        if assunto:
            encontrados = self.conhecimento.buscar(assunto)
            if encontrados:
                linhas = [f"Encontrei estes conhecimentos sobre {assunto}:"]
                for item in encontrados:
                    linhas.append(f"- {item['conteudo']}")
                    if item.get("fonte"):
                        linhas.append(f"  Fonte: {item['fonte']}")
                mensagem = "\n".join(linhas)
            else:
                mensagem = (
                    f"Ainda não tenho conhecimentos registrados sobre {assunto}. "
                    "Ainda não sei responder a isso porque esse assunto não está na minha base."
                )
                return ResultadoNEX(mensagem, "desconhecida", 0.20)
            return ResultadoNEX(mensagem, "consultar_conhecimento", 1.0)

        if re.search(
            r"\b(o que voce lembra|o que voce sabe sobre mim|mostre sua memoria|mostrar memoria|listar memorias)\b",
            normalizada,
        ):
            lembrancas = self.memoria.listar()
            if not lembrancas:
                mensagem = "Minha memória ainda está vazia."
            else:
                linhas = ["Estas são as informações que guardei:"]
                for item in lembrancas:
                    linhas.append(f"- {item['conteudo']} (ID: {item['id']})")
                mensagem = "\n".join(linhas)
            return ResultadoNEX(mensagem, "consultar_memoria", 1.0)

        # Guardar memória pessoal é uma ação explícita.
        lembranca = re.match(
            r"^(?:lembre-se de que|lembre que|guarde que)\s+(.+)$",
            texto,
            re.IGNORECASE,
        )
        if lembranca:
            conteudo = lembranca.group(1).strip()
            identificador = self.memoria.lembrar(conteudo)
            return ResultadoNEX(
                f"Vou guardar isso na minha memória. Identificador: {identificador}",
                "guardar_memoria",
                1.0,
            )

        apagar = re.match(
            r"^(?:esqueca|apague|remova) (?:a lembranca )?([a-f0-9]{32})$",
            normalizada,
        )
        if apagar:
            removida = self.memoria.esquecer(apagar.group(1))
            mensagem = (
                "Informação removida da memória."
                if removida
                else "Não encontrei uma lembrança com esse identificador."
            )
            return ResultadoNEX(mensagem, "esquecer_memoria", 1.0)

        if re.search(
            r"\b(esqueca essa informacao|esqueca isso|apague essa informacao)\b",
            normalizada,
        ):
            return ResultadoNEX(
                "Para não apagar a lembrança errada, diga 'esqueça' seguido do ID que aparece quando consulto minha memória.",
                "confirmar_esquecimento",
                1.0,
            )

        intencao, confianca = self.detector.detectar(texto)
        respostas = {
            "saudacao": [
                "Olá! Eu sou a NEX. Como posso ajudar?",
                "E aí! Que bom receber sua mensagem.",
                "Oi! O que vamos explorar hoje?",
            ],
            "identidade": [
                "Sou a NEX AI, uma inteligência artificial experimental em desenvolvimento.",
                "Meu nome é NEX! Ainda estou aprendendo e evoluindo.",
                "Eu sou a NEX, um projeto de IA criado para crescer aos poucos.",
            ],
            "ajuda": [
                "Claro! Diga no que você precisa de ajuda.",
                "Posso tentar ajudar. O que você quer fazer?",
                "Vamos lá! Explique o que você precisa.",
            ],
            "despedida": [
                "Até mais! Foi bom conversar com você.",
                "Tchau! Até a próxima conversa.",
                "Até logo! Estarei por aqui quando quiser continuar.",
            ],
            "desconhecida": [
                "Ainda não sei responder a isso. Minha compreensão está em desenvolvimento.",
                "Não entendi muito bem. Pode explicar de outro jeito?",
                "Essa ainda é uma coisa nova para mim. Não sei responder por enquanto.",
            ],
        }
        opcoes = respostas.get(
            intencao,
            ["Não consegui identificar essa intenção. Ainda estou em desenvolvimento."],
        )
        anterior = self._ultima_resposta_por_intencao.get(intencao)
        disponiveis = [opcao for opcao in opcoes if opcao != anterior] or opcoes
        mensagem = random.choice(disponiveis)
        self._ultima_resposta_por_intencao[intencao] = mensagem
        return ResultadoNEX(
            mensagem=mensagem,
            intencao=intencao,
            confianca=max(0.0, min(1.0, float(confianca))),
        )
