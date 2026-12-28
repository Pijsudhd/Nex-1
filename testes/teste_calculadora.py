import unittest
from interpretador import InterpretadorNEX


class TesteCalculadoraNEX(unittest.TestCase):
    def executar_operacao(self, comando):
        interpretador = InterpretadorNEX()
        interpretador.executar("guardar 20 em a\nguardar 5 em b\n" + comando)
        return interpretador.resultado

    def test_somar(self):
        self.assertEqual(self.executar_operacao("somar a com b"), 25)

    def test_subtrair(self):
        self.assertEqual(self.executar_operacao("subtrair a com b"), 15)

    def test_multiplicar(self):
        self.assertEqual(self.executar_operacao("multiplicar a com b"), 100)

    def test_dividir(self):
        self.assertEqual(self.executar_operacao("dividir a com b"), 4)

    def test_divisao_por_zero(self):
        interpretador = InterpretadorNEX()
        with self.assertRaises(ZeroDivisionError):
            interpretador.executar("guardar 10 em a\nguardar 0 em b\ndividir a com b")


if __name__ == "__main__":
    unittest.main()
