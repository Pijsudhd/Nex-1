# Comandos da NEX 0.1

A NEX é uma linguagem de programação experimental em português brasileiro.

## Criar variáveis

Use `guardar` para armazenar um valor:

```nex
guardar 10 em idade
guardar "Olá!" em saudacao
```

## Operações matemáticas

As operações disponíveis são:

```nex
somar 10 com 5
subtrair 10 com 5
multiplicar 10 com 5
dividir 10 com 5
```

O resultado fica disponível na variável especial `resultado`.

## Mostrar valores

```nex
mostrar resultado
mostrar idade
mostrar "Texto na tela"
```

## Comentários

Linhas iniciadas com `#` são ignoradas pelo interpretador.

## Executar um programa

Com Python instalado, abra o terminal na pasta do projeto e execute:

```bash
python principal.py calculadora.nex
```

## Limites desta versão

A NEX 0.1 oferece variáveis, operações matemáticas e saída de texto. Estruturas condicionais, repetições e entrada do usuário serão adicionadas em versões futuras.
