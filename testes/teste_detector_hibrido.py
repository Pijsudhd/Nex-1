import unittest

from nex_ai.core import DetectorHibrido, NEXCore


class DetectorFalso:
    def __init__(self, resultado):
        self.resultado = resultado

    def detectar(self, texto):
        return self.resultado


class TesteDetectorHibrido(unittest.TestCase):
    def test_nucleo_usa_detector_hibrido_por_padrao(self):
        nex = NEXCore()
        self.assertIsInstance(nex.detector, DetectorHibrido)
        resultado = nex.processar("Olá, NEX!")
        self.assertEqual(resultado.intencao, "saudacao")

    def test_usa_regras_quando_rede_nao_reconhece(self):
        detector = DetectorHibrido(
            detector_neural=DetectorFalso(("desconhecida", 0.0))
        )
        self.assertEqual(detector.detectar("oi")[0], "saudacao")

    def test_usa_regras_quando_confianca_e_baixa(self):
        detector = DetectorHibrido(
            detector_neural=DetectorFalso(("ajuda", 0.40))
        )
        self.assertEqual(detector.detectar("oi")[0], "saudacao")

    def test_prioriza_rede_quando_confianca_e_suficiente(self):
        detector = DetectorHibrido(
            detector_neural=DetectorFalso(("ajuda", 0.95))
        )
        self.assertEqual(detector.detectar("oi")[0], "ajuda")


if __name__ == "__main__":
    unittest.main()
