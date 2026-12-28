# NEX

Uma linguagem de programação experimental em português brasileiro e o projeto de uma inteligência artificial própria: a NEX AI.

## NEX AI — primeiro protótipo

O pacote `nex_ai/` contém o primeiro núcleo experimental da NEX AI:

- `nex_ai/core.py` — recebe mensagens, identifica intenções básicas e organiza respostas.
- `nex_ai/demo.py` — modo de conversa pelo terminal.
- `testes/teste_nex_core.py` — testes iniciais do núcleo.

### Executar o protótipo

Com Python 3.10 ou superior, na pasta principal do repositório, execute:

```bash
python -m nex_ai.demo
```

Para executar os testes:

```bash
python -m unittest discover -s testes -v
```

**Memória persistente:** a classe `MemoriaNEX` grava lembranças explicitamente solicitadas pelo programa em `dados/memoria.json`. Os dados ficam no dispositivo onde o programa é executado; não são sincronizados automaticamente entre aparelhos.\n\n**Limitação importante:** esta versão usa regras simples para reconhecer algumas intenções. Ainda não possui rede neural, aprendizado automático ou compreensão geral. A memória é um armazenamento simples, não significa que a NEX aprendeu automaticamente com cada conversa.

## NEX Studio (prévia web)

O repositório também contém uma primeira interface web para escrever e executar programas NEX diretamente no navegador:

- `index.html` — estrutura do editor.
- `style.css` — visual adaptado para celular e computador.
- `nex.js` — interpretador JavaScript da prévia web.

### Como publicar com GitHub Pages

1. Abra **Settings** do repositório.
2. Entre em **Pages**.
3. Em **Build and deployment**, selecione **Deploy from a branch**.
4. Escolha a branch **main** e a pasta **/(root)**.
5. Salve e aguarde a publicação.

Endereço esperado: `https://pijsudhd.github.io/Nex-1/`

## Comandos disponíveis na prévia 0.1

```nex
guardar 20 em numero1
guardar 5 em numero2
somar numero1 com numero2
mostrar resultado
```

A prévia web implementa o conjunto inicial de comandos da NEX 0.1: `guardar`, `somar`, `subtrair`, `multiplicar`, `dividir` e `mostrar`. Ela roda no próprio navegador e, por enquanto, não substitui o interpretador Python do projeto.

## Estrutura principal

- `principal.py` e `interpretador.py` — interpretador original em Python.
- `calculadora.nex` — exemplo de programa.
- `nex_ai/` — primeiro protótipo da inteligência artificial.
- `testes/` — testes automatizados.
- `documentacao/` — documentação dos comandos.
- `index.html`, `style.css` e `nex.js` — NEX Studio web.

Projeto em desenvolvimento.
