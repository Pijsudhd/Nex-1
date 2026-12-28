const editor = document.getElementById("code");
const output = document.getElementById("output");
const statusText = document.getElementById("status");
const lineCount = document.getElementById("line-count");

const exemploInicial = `# Meu primeiro programa em NEX

guardar 20 em numero1
guardar 5 em numero2

somar numero1 com numero2

mostrar resultado`;

function atualizarLinhas() {
  const total = editor.value.split("\\n").length;
  lineCount.textContent = total + (total === 1 ? " linha" : " linhas");
}
editor.addEventListener("input", atualizarLinhas);
atualizarLinhas();

function executarNEX(codigo) {
  const variaveis = Object.create(null);
  let resultado;
  const saidas = [];

  function obterValor(texto, linha) {
    const valor = texto.trim();
    if (Object.prototype.hasOwnProperty.call(variaveis, valor)) return variaveis[valor];
    if (valor === "resultado" && resultado !== undefined) return resultado;
    if ((valor.startsWith('"') && valor.endsWith('"')) || (valor.startsWith("'") && valor.endsWith("'"))) {
      return valor.slice(1, -1);
    }
    if (/^-?\\d+$/.test(valor)) return Number.parseInt(valor, 10);
    if (/^-?(?:\\d+\\.\\d*|\\d*\\.\\d+)$/.test(valor)) return Number.parseFloat(valor);
    throw new Error(`Linha ${linha}: valor ou variável não encontrado: ${valor}`);
  }

  codigo.split("\\n").forEach((linhaOriginal, indice) => {
    const linha = indice + 1;
    const comando = linhaOriginal.trim();
    if (!comando || comando.startsWith("#")) return;

    let partes = comando.match(/^guardar\\s+(.+?)\\s+em\\s+([A-Za-z_][A-Za-z0-9_]*)$/i);
    if (partes) {
      variaveis[partes[2]] = obterValor(partes[1], linha);
      return;
    }

    partes = comando.match(/^(somar|subtrair|multiplicar|dividir)\\s+(.+?)\\s+com\\s+(.+)$/i);
    if (partes) {
      const a = obterValor(partes[2], linha);
      const b = obterValor(partes[3], linha);
      if (typeof a !== "number" || typeof b !== "number") {
        throw new Error(`Linha ${linha}: as operações matemáticas precisam de números.`);
      }
      switch (partes[1].toLowerCase()) {
        case "somar": resultado = a + b; break;
        case "subtrair": resultado = a - b; break;
        case "multiplicar": resultado = a * b; break;
        case "dividir":
          if (b === 0) throw new Error(`Linha ${linha}: não é possível dividir por zero.`);
          resultado = a / b;
          break;
      }
      return;
    }

    partes = comando.match(/^mostrar\\s+(.+)$/i);
    if (partes) {
      saidas.push(String(obterValor(partes[1], linha)));
      return;
    }

    throw new Error(`Linha ${linha}: comando não reconhecido: ${comando}`);
  });

  return saidas.length ? saidas.join("\\n") : "Programa executado. Nenhuma saída foi solicitada.";
}

document.getElementById("run").addEventListener("click", () => {
  try {
    output.textContent = executarNEX(editor.value);
    statusText.textContent = "Executado sem erros";
  } catch (erro) {
    output.textContent = "ERRO: " + erro.message;
    statusText.textContent = "O programa encontrou um erro";
  }
});
document.getElementById("clear").addEventListener("click", () => {
  output.textContent = "Terminal limpo.";
  statusText.textContent = "Pronto para executar";
});
document.getElementById("reset").addEventListener("click", () => {
  editor.value = exemploInicial;
  atualizarLinhas();
  output.textContent = "Exemplo restaurado. Clique em Executar programa.";
  statusText.textContent = "Pronto para executar";
});
