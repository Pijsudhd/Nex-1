# NEX

Uma linguagem de programação experimental em português brasileiro.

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

Depois da publicação, o endereço esperado será:
`https://pijsudhd.github.io/Nex-1/`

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
- `testes/` — testes automatizados.
- `documentacao/` — documentação dos comandos.
- `index.html`, `style.css` e `nex.js` — NEX Studio web.

Projeto em desenvolvimento.
