import unittest

from nex_ai.interpretacao import InterpretadorLinguagem, normalizar


class TesteInterpretadorLinguagem(unittest.TestCase):
    def setUp(self):
        self.interpretador = InterpretadorLinguagem()

    def test_normaliza_acentos_e_espacos(self):
        self.assertEqual(normalizar("  OLÁ   NEX "), "ola nex")

    def test_reconhece_saudacao(self):
        self.assertEqual(self.interpretador.detectar_intencao("E aí!")[0], "saudacao")

    def test_reconhece_identidade(self):
        self.assertEqual(
            self.interpretador.detectar_intencao("Como você se chama?")[0],
            "identidade",
        )

    def test_reconhece_ajuda(self):
        self.assertEqual(
            self.interpretador.detectar_intencao("O que posso fazer?")[0],
            "ajuda",
        )

    def test_nao_classifica_frase_desconhecida(self):
        self.assertEqual(
            self.interpretador.detectar_intencao("Conte uma história sobre estrelas.")[0],
            "desconhecida",
        )

    def test_extrai_assunto_de_variacao(self):
        self.assertEqual(
            self.interpretador.extrair_assunto("Me fale sobre Marte."),
            "marte",
        )

    def test_retorna_none_quando_nao_e_pergunta_suportada(self):
        self.assertIsNone(self.interpretador.extrair_assunto("Bom dia, NEX!"))


if __name__ == "__main__":
    unittest.main()
