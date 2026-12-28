import tempfile
import unittest
from pathlib import Path

from nex_ai import NEXCore
from nex_ai.memoria import MemoriaNEX
from nex_ai.conhecimento import BaseConhecimentoNEX


class TesteNEXCore(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        raiz = Path(self.pasta.name)
        memoria = MemoriaNEX(raiz / "memoria.json")
        conhecimento = BaseConhecimentoNEX(raiz / "conhecimento.json")
        self.nex = NEXCore(memoria=memoria, conhecimento=conhecimento)

    def tearDown(self):
        self.pasta.cleanup()

    def test_reconhece_saudacao(self):
        resultado = self.nex.processar("Olá, NEX!")
        self.assertEqual(resultado.intencao, "saudacao")
        self.assertGreaterEqual(resultado.confianca, 0.9)

    def test_reconhece_pergunta_de_identidade(self):
        resultado = self.nex.processar("Quem é você?")
        self.assertEqual(resultado.intencao, "identidade")

    def test_reconhece_variacao_de_saudacao(self):
        resultado = self.nex.processar("E aí, NEX!")
        self.assertEqual(resultado.intencao, "saudacao")

    def test_reconhece_variacao_de_identidade(self):
        resultado = self.nex.processar("Como você se chama?")
        self.assertEqual(resultado.intencao, "identidade")

    def test_consulta_conhecimento_com_outra_formulacao(self):
        self.nex.processar("Aprenda que Júpiter é um planeta.")
        resultado = self.nex.processar("Me fale sobre Júpiter.")
        self.assertEqual(resultado.intencao, "consultar_conhecimento")
        self.assertIn("Júpiter é um planeta", resultado.mensagem)

    def test_trata_entrada_vazia(self):
        resultado = self.nex.processar("   ")
        self.assertEqual(resultado.intencao, "entrada_vazia")

    def test_nao_inventa_resposta_para_assunto_desconhecido(self):
        resultado = self.nex.processar("Explique a teoria quântica.")
        self.assertEqual(resultado.intencao, "desconhecida")
        self.assertIn("não sei responder", resultado.mensagem)

    def test_guarda_e_recupera_lembranca(self):
        guardar = self.nex.processar("Lembre-se de que estou criando a NEX.")
        self.assertEqual(guardar.intencao, "guardar_memoria")
        consultar = self.nex.processar("O que você lembra?")
        self.assertEqual(consultar.intencao, "consultar_memoria")
        self.assertIn("estou criando a NEX", consultar.mensagem)

    def test_memoria_persiste_apos_recriar_nucleo(self):
        self.nex.processar("Lembre-se de que a NEX é um projeto experimental.")
        raiz = Path(self.pasta.name)
        outro_nucleo = NEXCore(
            memoria=MemoriaNEX(raiz / "memoria.json"),
            conhecimento=BaseConhecimentoNEX(raiz / "conhecimento.json"),
        )
        resultado = outro_nucleo.processar("O que você lembra?")
        self.assertIn("projeto experimental", resultado.mensagem)

    def test_esquece_por_identificador(self):
        guardado = self.nex.processar("Lembre-se de que este dado será removido.")
        identificador = guardado.mensagem.split("Identificador: ")[1]
        apagado = self.nex.processar(f"Esqueça {identificador}")
        self.assertEqual(apagado.intencao, "esquecer_memoria")
        self.assertEqual(self.nex.memoria.listar(), [])

    def test_aprende_e_consulta_conhecimento(self):
        aprender = self.nex.processar("Aprenda que a Terra orbita o Sol.")
        self.assertEqual(aprender.intencao, "adicionar_conhecimento")
        consultar = self.nex.processar("O que você sabe sobre a Terra?")
        self.assertEqual(consultar.intencao, "consultar_conhecimento")
        self.assertIn("Terra orbita o Sol", consultar.mensagem)

    def test_conhecimento_persiste_apos_recriar_nucleo(self):
        self.nex.processar("Aprenda que Marte é um planeta.")
        raiz = Path(self.pasta.name)
        outro_nucleo = NEXCore(
            memoria=MemoriaNEX(raiz / "memoria.json"),
            conhecimento=BaseConhecimentoNEX(raiz / "conhecimento.json"),
        )
        resposta = outro_nucleo.processar("O que você sabe sobre Marte?")
        self.assertIn("Marte é um planeta", resposta.mensagem)

    def test_nao_inventa_conhecimento_ausente(self):
        resposta = self.nex.processar("O que você sabe sobre Saturno?")
        self.assertIn("Ainda não tenho conhecimentos registrados", resposta.mensagem)


if __name__ == "__main__":
    unittest.main()
