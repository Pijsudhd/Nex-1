import tempfile
import unittest
from pathlib import Path

from nex_ai.rede_neural import RedeNeuralNEX, DetectorNeural, criar_rede_padrao


class TesteRedeNeuralNEX(unittest.TestCase):
    def setUp(self):
        self.rede = criar_rede_padrao(epocas=700)

    def test_aprende_exemplos_de_saudacao(self):
        intencao, confianca = self.rede.prever("Olá")
        self.assertEqual(intencao, "saudacao")
        self.assertGreater(confianca, 0.5)

    def test_aprende_exemplos_de_identidade(self):
        intencao, _ = self.rede.prever("Qual é seu nome?")
        self.assertEqual(intencao, "identidade")

    def test_aprende_exemplos_de_ajuda(self):
        intencao, _ = self.rede.prever("Preciso de ajuda")
        self.assertEqual(intencao, "ajuda")

    def test_texto_sem_palavras_conhecidas_e_desconhecido(self):
        intencao, confianca = self.rede.prever("xilofone meteorito")
        self.assertEqual(intencao, "desconhecida")
        self.assertEqual(confianca, 0.0)

    def test_salva_e_carrega_rede_treinada(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "rede.json"
            self.rede.salvar(caminho)
            carregada = RedeNeuralNEX.carregar(caminho)
            self.assertEqual(
                self.rede.prever("Olá"),
                carregada.prever("Olá"),
            )

    def test_detector_neural_usa_a_rede(self):
        detector = DetectorNeural(self.rede)
        intencao, confianca = detector.detectar("Como você se chama?")
        self.assertEqual(intencao, "identidade")
        self.assertGreater(confianca, 0.5)

    def test_nao_preve_antes_do_treinamento(self):
        rede = RedeNeuralNEX()
        with self.assertRaises(RuntimeError):
            rede.prever("oi")


if __name__ == "__main__":
    unittest.main()
