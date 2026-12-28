"""Memória persistente e local da NEX AI.

As informações só são salvas quando o programa chama lembrar().
Esta primeira versão usa um arquivo JSON simples, sem enviar dados à internet.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


class MemoriaNEX:
    """Armazena e recupera lembranças em um arquivo JSON local."""

    def __init__(self, caminho=None):
        self.caminho = Path(caminho) if caminho else Path("dados") / "memoria.json"
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        if not self.caminho.exists():
            self._salvar_arquivo([])

    def _ler_arquivo(self):
        try:
            with self.caminho.open("r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except json.JSONDecodeError as erro:
            raise ValueError("O arquivo de memória está inválido.") from erro

        if not isinstance(dados, list):
            raise ValueError("O arquivo de memória precisa conter uma lista.")
        return dados

    def _salvar_arquivo(self, lembrancas):
        temporario = self.caminho.with_suffix(self.caminho.suffix + ".tmp")
        with temporario.open("w", encoding="utf-8") as arquivo:
            json.dump(lembrancas, arquivo, ensure_ascii=False, indent=2)
        temporario.replace(self.caminho)

    def lembrar(self, conteudo, categoria="geral"):
        """Salva uma lembrança e devolve seu identificador."""
        if not isinstance(conteudo, str) or not conteudo.strip():
            raise ValueError("A lembrança precisa ter conteúdo.")
        if not isinstance(categoria, str) or not categoria.strip():
            raise ValueError("A categoria precisa ser um texto.")

        lembrancas = self._ler_arquivo()
        lembranca = {
            "id": uuid4().hex,
            "conteudo": conteudo.strip(),
            "categoria": categoria.strip().lower(),
            "criada_em": datetime.now(timezone.utc).isoformat(),
        }
        lembrancas.append(lembranca)
        self._salvar_arquivo(lembrancas)
        return lembranca["id"]

    def listar(self, categoria=None):
        """Retorna todas as lembranças, opcionalmente filtradas por categoria."""
        lembrancas = self._ler_arquivo()
        if categoria is not None:
            categoria = categoria.strip().lower()
            lembrancas = [item for item in lembrancas if item["categoria"] == categoria]
        return lembrancas

    def buscar(self, termo):
        """Busca palavras no conteúdo e na categoria das lembranças."""
        if not isinstance(termo, str) or not termo.strip():
            return []
        termo = termo.casefold()
        return [
            item for item in self._ler_arquivo()
            if termo in item["conteudo"].casefold()
            or termo in item["categoria"].casefold()
        ]

    def esquecer(self, identificador):
        """Remove uma lembrança pelo identificador. Retorna True se encontrou."""
        lembrancas = self._ler_arquivo()
        restantes = [item for item in lembrancas if item["id"] != identificador]
        if len(restantes) == len(lembrancas):
            return False
        self._salvar_arquivo(restantes)
        return True
