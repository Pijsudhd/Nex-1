import unittest

from nex_ai import NEXCore


class DetectorFixo:
    def __init__(self, intencao):
        self.intencao = intencao

    def detectar(self, texto):
        return self.intencao, 1.0


class TesteRespostasVariadas(unittest.TestCase):
    def test_respostas_da_mesma_intencao_variem(self):
        nex = NEXCore(detector=DetectorFixo("despedida"))
        primeira = nex.processar("Até mais!")
        segunda = nex.processar("Tchau!")

        self.assertEqual(primeira.intencao, "despedida")
        self.assertEqual(segunda.intencao, "despedida")
        self.assertNotEqual(primeira.mensagem, segunda.mensagem)


if __name__ == "__main__":
    unittest.main()
