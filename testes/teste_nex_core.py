import tempfile
import unittest
from pathlib import Path

from nex_ai import NEXCore
from nex_ai.memoria import MemoriaNEX


class TesteNEXCore(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        memoria = MemoriaNEX(Path(self.pasta.name) / "memoria.json")
        self.nex = NEXCore(memoria=memoria)

    def tearDown(self):
        self.pasta.cleanup()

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

    def test_guarda_e_recupera_lembranca(self):
        guardar = self.nex.processar("Lembre-se de que estou criando a NEX.")
        self.assertEqual(guardar.intencao, "guardar_memoria")
        consultar = self.nex.processar("O que você lembra?")
        self.assertEqual(consultar.intencao, "consultar_memoria")
        self.assertIn("estou criando a NEX", consultar.mensagem)

    def test_memoria_persiste_apos_recriar_nucleo(self):
        self.nex.processar("Lembre-se de que a NEX é um projeto experimental.")
        nova_memoria = MemoriaNEX(Path(self.pasta.name) / "memoria.json")
        outro_nucleo = NEXCore(memoria=nova_memoria)
        resultado = outro_nucleo.processar("O que você lembra?")
        self.assertIn("projeto experimental", resultado.mensagem)

    def test_esquece_por_identificador(self):
        guardado = self.nex.processar("Lembre-se de que este dado será removido.")
        identificador = guardado.mensagem.split("Identificador: ")[1]
        apagado = self.nex.processar(f"Esqueça {identificador}")
        self.assertEqual(apagado.intencao, "esquecer_memoria")
        self.assertEqual(self.nex.memoria.listar(), [])


if __name__ == "__main__":
    unittest.main()
