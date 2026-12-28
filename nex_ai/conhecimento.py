"""Base de conhecimento local da NEX AI.

Guarda fatos e conceitos separados das lembranças pessoais.
Os dados ficam em JSON no dispositivo/ambiente onde o programa roda.
"""

import json
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


class BaseConhecimentoNEX:
    """Armazena, lista e pesquisa conhecimentos em um arquivo JSON."""

    def __init__(self, caminho=None):
        self.caminho = Path(caminho) if caminho else Path("dados") / "conhecimento.json"
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        if not self.caminho.exists():
            self._salvar_arquivo([])

    def _ler_arquivo(self):
        try:
            with self.caminho.open("r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except json.JSONDecodeError as erro:
            raise ValueError("O arquivo de conhecimento está inválido.") from erro

        if not isinstance(dados, list):
            raise ValueError("O arquivo de conhecimento precisa conter uma lista.")
        return dados

    def _salvar_arquivo(self, conhecimentos):
        temporario = self.caminho.with_suffix(self.caminho.suffix + ".tmp")
        with temporario.open("w", encoding="utf-8") as arquivo:
            json.dump(conhecimentos, arquivo, ensure_ascii=False, indent=2)
        temporario.replace(self.caminho)

    def adicionar(self, conteudo, categoria="geral", fonte=None):
        """Adiciona um fato/conceito e devolve seu identificador."""
        if not isinstance(conteudo, str) or not conteudo.strip():
            raise ValueError("O conhecimento precisa ter conteúdo.")
        if not isinstance(categoria, str) or not categoria.strip():
            raise ValueError("A categoria precisa ser um texto.")
        if fonte is not None and (not isinstance(fonte, str) or not fonte.strip()):
            raise ValueError("A fonte precisa ser um texto não vazio ou None.")

        conhecimentos = self._ler_arquivo()
        item = {
            "id": uuid4().hex,
            "conteudo": conteudo.strip(),
            "categoria": categoria.strip().lower(),
            "fonte": fonte.strip() if fonte else None,
            "criado_em": datetime.now(timezone.utc).isoformat(),
        }
        conhecimentos.append(item)
        self._salvar_arquivo(conhecimentos)
        return item["id"]

    def listar(self, categoria=None):
        """Lista conhecimentos, opcionalmente filtrados por categoria."""
        conhecimentos = self._ler_arquivo()
        if categoria is not None:
            if not isinstance(categoria, str):
                raise ValueError("A categoria precisa ser um texto.")
            categoria = categoria.strip().lower()
            conhecimentos = [
                item for item in conhecimentos
                if item["categoria"] == categoria
            ]
        return conhecimentos

    def buscar(self, termo):
        """Pesquisa um termo no conteúdo, categoria ou fonte."""
        if not isinstance(termo, str) or not termo.strip():
            return []
        def normalizar_busca(texto):
            texto = unicodedata.normalize("NFD", texto.casefold())
            return "".join(
                caractere for caractere in texto
                if unicodedata.category(caractere) != "Mn"
            )

        termo = normalizar_busca(termo)
        return [
            item for item in self._ler_arquivo()
            if termo in normalizar_busca(item["conteudo"])
            or termo in normalizar_busca(item["categoria"])
            or (item["fonte"] and termo in normalizar_busca(item["fonte"]))
        ]

    def remover(self, identificador):
        """Remove um conhecimento pelo ID. Retorna True se encontrou."""
        conhecimentos = self._ler_arquivo()
        restantes = [item for item in conhecimentos if item["id"] != identificador]
        if len(restantes) == len(conhecimentos):
            return False
        self._salvar_arquivo(restantes)
        return True
