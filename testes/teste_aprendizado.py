import tempfile
import unittest
from pathlib import Path

from nex_ai.aprendizado import AprendizadoNEX
from nex_ai.core import DetectorHibrido, NEXCore
from nex_ai.rede_neural import criar_rede_padrao


class TesteAprendizadoNEX(unittest.TestCase):
    def test_adiciona_exemplo_e_treina_nova_intencao(self):
        with tempfile.TemporaryDirectory() as pasta:
            rede = criar_rede_padrao()
            aprendizado = AprendizadoNEX(
                rede, Path(pasta) / "exemplos.json"
            )
            total = aprendizado.adicionar_exemplo("Até mais!", "despedida")

            self.assertEqual(total, 19)
            self.assertEqual(rede.prever("Até mais!")[0], "despedida")

    def test_exemplos_persistem_apos_reabrir(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "exemplos.json"
            aprendizado = AprendizadoNEX(criar_rede_padrao(), caminho)
            aprendizado.adicionar_exemplo("Até logo!", "despedida")

            outra_rede = criar_rede_padrao()
            outro_aprendizado = AprendizadoNEX(outra_rede, caminho)

            self.assertIn(("Até logo!", "despedida"), outro_aprendizado.listar_exemplos())
            self.assertEqual(outra_rede.prever("Até logo!")[0], "despedida")

    def test_rejeita_exemplo_vazio(self):
        with tempfile.TemporaryDirectory() as pasta:
            aprendizado = AprendizadoNEX(
                criar_rede_padrao(), Path(pasta) / "exemplos.json"
            )
            with self.assertRaises(ValueError):
                aprendizado.adicionar_exemplo("", "despedida")

    def test_nexcore_disponibiliza_aprendizado(self):
        with tempfile.TemporaryDirectory() as pasta:
            detector = DetectorHibrido(
                caminho_aprendizado=Path(pasta) / "exemplos.json"
            )
            nex = NEXCore(detector=detector)
            resultado = nex.aprender_intencao("Até mais!", "despedida")

            self.assertEqual(resultado.intencao, "aprender_intencao")
            self.assertEqual(detector.detectar("Até mais!")[0], "despedida")

    def test_nao_duplica_exemplo_igual(self):
        with tempfile.TemporaryDirectory() as pasta:
            aprendizado = AprendizadoNEX(
                criar_rede_padrao(), Path(pasta) / "exemplos.json"
            )
            total = aprendizado.adicionar_exemplo("Até mais!", "despedida")
            total_apos_repetir = aprendizado.adicionar_exemplo(
                "Até mais!", "despedida"
            )
            self.assertEqual(total, total_apos_repetir)


if __name__ == "__main__":
    unittest.main()
