import tempfile
import unittest
from pathlib import Path

from nex_ai.memoria import MemoriaNEX


class TesteMemoriaNEX(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.pasta.name) / "memoria.json"
        self.memoria = MemoriaNEX(self.arquivo)

    def tearDown(self):
        self.pasta.cleanup()

    def test_salva_e_recupera_apos_reabrir(self):
        identificador = self.memoria.lembrar("A NEX está aprendendo.", "projeto")
        outra_memoria = MemoriaNEX(self.arquivo)
        lembrancas = outra_memoria.listar()
        self.assertEqual(len(lembrancas), 1)
        self.assertEqual(lembrancas[0]["id"], identificador)
        self.assertEqual(lembrancas[0]["categoria"], "projeto")

    def test_busca_por_termo(self):
        self.memoria.lembrar("Python é uma linguagem.", "estudo")
        self.assertEqual(len(self.memoria.buscar("python")), 1)

    def test_filtra_categoria(self):
        self.memoria.lembrar("Primeira lembrança", "projeto")
        self.memoria.lembrar("Outra lembrança", "pessoal")
        self.assertEqual(len(self.memoria.listar("projeto")), 1)

    def test_esquece_lembranca(self):
        identificador = self.memoria.lembrar("Lembrança temporária")
        self.assertTrue(self.memoria.esquecer(identificador))
        self.assertEqual(self.memoria.listar(), [])

    def test_nao_aceita_lembranca_vazia(self):
        with self.assertRaises(ValueError):
            self.memoria.lembrar("   ")


if __name__ == "__main__":
    unittest.main()
