import unittest

from nex_ai import NEXCore


class TesteNEXCore(unittest.TestCase):
    def setUp(self):
        self.nex = NEXCore()

    def test_reconhece_saudacao(self):
        resultado = self.nex.processar("Olá, NEX!")
        self.assertEqual(resultado.intencao, "saudacao")
        self.assertGreaterEqual(resultado.confianca, 0.9)

    def test_reconhece_pergunta_de_identidade(self):
        resultado = self.nex.processar("Quem é você?")
        self.assertEqual(resultado.intencao, "identidade")

    def test_trata_entrada_vazia(self):
        resultado = self.nex.processar("   ")
        self.assertEqual(resultado.intencao, "entrada_vazia")

    def test_nao_inventa_resposta_para_assunto_desconhecido(self):
        resultado = self.nex.processar("Explique a teoria quântica.")
        self.assertEqual(resultado.intencao, "desconhecida")
        self.assertIn("não sei responder", resultado.mensagem)


if __name__ == "__main__":
    unittest.main()
