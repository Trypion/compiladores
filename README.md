# Trabalho — Introdução a Compiladores

## Autores

- Israel Schmitt Joaquim — 20200617
- Bruno Bruno Duarte — 21100498

## Introdução

Implementação de um analisador léxico e um analisador sintático preditivo em Python.

## Índice de arquivos

- `lexer.py` — analisador léxico
- `parser.py` — analisador sintático preditivo
- `programa_lsi_50.txt` — arquivo de teste válido (mais de 50 linhas)
- `err1_missing_semicolon.txt` — caso de teste (parser): ponto e vírgula faltando
- `err2_missing_brace.txt` — caso de teste (parser): chave de fechamento faltando
- `err3_bad_expression.txt` — caso de teste (parser): expressão inválida
- `input_lexico_bad.txt` — arquivo de teste com erros léxicos
- `input_lexico_ok.txt` — arquivo de teste léxico válido
- `LL(1)_Parser_Generator.htm` — tabela de transição e conjuntos FIRST/FOLLOW
- `Parte_2.pdf` — explicações da Parte 2
- `gramatica_transformada_LL(1).txt` — gramática transformada (para uso pelo parser)

## Executando (requisitos)

- Requisitos: Python 3.12.3 ou superior
- Tanto o lexer quanto o parser aceitam um arquivo `.txt` como argumento. Se nenhum arquivo for passado, um código de exemplo embutido será usado.
- O arquivo de entrada deve ficar na mesma pasta que os scripts.

## Uso

Passando um arquivo como argumento:

```bash
python lexer.py nome_do_arquivo
```

## Exemplos de testes

- Lexer com entrada válida:

```bash
python lexer.py input_lexico_ok.txt
```

- Lexer com entrada inválida (erros léxicos):

```bash
python lexer.py input_lexico_bad.txt
```

- Parser com arquivo válido (≥ 50 linhas):

```bash
python parser.py programa_lsi_50.txt
```

- Três testes para o parser (sem erros léxicos, com erro sintático):

1) ponto e vírgula faltando

```bash
python parser.py err1_missing_semicolon.txt
```

2) chave de fechamento faltando

```bash
python parser.py err2_missing_brace.txt
```

3) expressão usada de forma errada

```bash
python parser.py err3_bad_expression.txt
```