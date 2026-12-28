import tempfile
import unittest
from pathlib import Path

from nex_ai.conhecimento import BaseConhecimentoNEX


class TesteBaseConhecimentoNEX(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.pasta.name) / "conhecimento.json"
        self.base = BaseConhecimentoNEX(self.arquivo)

    def tearDown(self):
        self.pasta.cleanup()

    def test_adiciona_e_recupera_apos_reabrir(self):
        identificador = self.base.adicionar(
            "A água é formada por hidrogênio e oxigênio.",
            "ciencia",
            "Exemplo de teste",
        )
        outra_base = BaseConhecimentoNEX(self.arquivo)
        itens = outra_base.listar()
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0]["id"], identificador)
        self.assertEqual(itens[0]["categoria"], "ciencia")
        self.assertEqual(itens[0]["fonte"], "Exemplo de teste")

    def test_busca_por_termo(self):
        self.base.adicionar("Python é uma linguagem de programação.", "tecnologia")
        self.assertEqual(len(self.base.buscar("python")), 1)

    def test_filtra_categoria(self):
        self.base.adicionar("A Terra orbita o Sol.", "astronomia")
        self.base.adicionar("Python executa instruções.", "tecnologia")
        self.assertEqual(len(self.base.listar("astronomia")), 1)

    def test_remove_por_identificador(self):
        identificador = self.base.adicionar("Conhecimento temporário.")
        self.assertTrue(self.base.remover(identificador))
        self.assertEqual(self.base.listar(), [])

    def test_nao_aceita_conhecimento_vazio(self):
        with self.assertRaises(ValueError):
            self.base.adicionar("   ")


if __name__ == "__main__":
    unittest.main()
