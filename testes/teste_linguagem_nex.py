import unittest

from nex_ai.linguagem_nex import LinguagemNEX


class TesteLinguagemNEX(unittest.TestCase):
    def setUp(self):
        self.linguagem = LinguagemNEX()

    def test_reconhece_soma(self):
        resultado = self.linguagem.analisar("somar numero1 com numero2")
        self.assertEqual(resultado["tipo"], "somar")
        self.assertIn("soma", resultado["explicacao"])

    def test_reconhece_variavel(self):
        resultado = self.linguagem.analisar("guardar 20 em numero1")
        self.assertEqual(resultado["tipo"], "guardar")
        self.assertIn("numero1", resultado["explicacao"])

    def test_reconhece_mostrar(self):
        resultado = self.linguagem.analisar("mostrar resultado")
        self.assertEqual(resultado["tipo"], "mostrar")

    def test_reconhece_comentario(self):
        resultado = self.linguagem.analisar("# uma observacao")
        self.assertEqual(resultado["tipo"], "comentario")

    def test_identifica_comando_desconhecido(self):
        resultado = self.linguagem.analisar("voar para a lua")
        self.assertEqual(resultado["tipo"], "desconhecido")

    def test_explicar_comando(self):
        explicacao = self.linguagem.explicar("somar 10 com 5")
        self.assertIn("soma", explicacao)

    def test_entrada_vazia(self):
        self.assertIsNone(self.linguagem.analisar(""))

if __name__ == "__main__":
    unittest.main()
