"""Armazena exemplos rotulados e retreina a rede neural da NEX."""

import json
from pathlib import Path

from .rede_neural import EXEMPLOS_INICIAIS


class AprendizadoNEX:
    """Gerencia exemplos de intenção persistentes para uma rede neural."""

    def __init__(self, rede, caminho="dados/exemplos_intencoes.json"):
        self.rede = rede
        self.caminho = Path(caminho)
        self.exemplos = list(EXEMPLOS_INICIAIS)

        if self.caminho.exists():
            try:
                dados = json.loads(self.caminho.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError) as erro:
                raise ValueError("O arquivo de exemplos da NEX está inválido.") from erro
            if not isinstance(dados, list):
                raise ValueError("O arquivo de exemplos precisa conter uma lista.")
            self.exemplos = []
            for item in dados:
                if (
                    not isinstance(item, dict)
                    or not isinstance(item.get("frase"), str)
                    or not isinstance(item.get("intencao"), str)
                    or not item["frase"].strip()
                    or not item["intencao"].strip()
                ):
                    raise ValueError("Existe um exemplo inválido no arquivo de aprendizado.")
                self.exemplos.append((item["frase"], item["intencao"]))

            if not self.exemplos:
                raise ValueError("O arquivo de aprendizado não pode estar vazio.")
            self.rede.treinar(self.exemplos)

    def adicionar_exemplo(self, frase: str, intencao: str) -> int:
        """Adiciona um exemplo, treina novamente e salva o conjunto completo."""
        if not isinstance(frase, str) or not frase.strip():
            raise ValueError("A frase precisa ser um texto não vazio.")
        if not isinstance(intencao, str) or not intencao.strip():
            raise ValueError("A intenção precisa ser um texto não vazio.")

        exemplo = (frase.strip(), intencao.strip().lower())
        if exemplo not in self.exemplos:
            novos_exemplos = self.exemplos + [exemplo]
        else:
            novos_exemplos = self.exemplos

        # Treina antes de atualizar o arquivo, para não persistir um conjunto inválido.
        self.rede.treinar(novos_exemplos)
        self.exemplos = novos_exemplos
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        dados = [
            {"frase": texto, "intencao": classe}
            for texto, classe in self.exemplos
        ]
        temporario = self.caminho.with_suffix(self.caminho.suffix + ".tmp")
        temporario.write_text(
            json.dumps(dados, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporario.replace(self.caminho)
        return len(self.exemplos)

    def listar_exemplos(self) -> list[tuple[str, str]]:
        """Retorna uma cópia dos exemplos usados no treinamento."""
        return list(self.exemplos)
