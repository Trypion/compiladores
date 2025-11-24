
# Trabalho Introdução a compiladores

Israel Schmitt Joaquim - 20200617 
Bruno Bruno Duarte - 21100498

### Intro

Implementação de um analisador lexico e um analisador sintático preditivo utilizando python.

### Indice de arquivos

- [lexer.py](lexer.py) - Analisador lexico
- [parser.py](parser.py) - Analisador sintático preditivo


- [programa_lsi_50.txt](programa_lsi_50.txt) - Arquivo para teste sem erros com mais de 50 linhas.

- [err1_missing_semicolon.txt](err1_missing_semicolon.txt) - Arquivo com erro para uso no <b>parser</b>.
- [err2_missing_brace.txt](err2_missing_brace.txt) - Arquivo com erro para uso no <b>parser</b>.
- [err3_bad_expression.txt](err3_bad_expression.txt) - Arquivo com erro para uso no <b>parser</b>.

- [input_lexico_bad.txt](input_lexico_bad.txt) - Arquivo com erro para uso no <b>lexer</b>.
- [input_lexico_ok.txt](input_lexico_ok.txt) - Arquivo sem erro para uso no <b>lexer</b>.

- [LL(1)_Parser_Generator.htm](LL(1)_Parser_Generator.htm) - Arquivo com a tabela de transição e o conjunto FIRST/FOLLOW

- [Parte_2.pdf](Parte_2.pdf) - PDF contendo as explicações da parte 2

- [gramatica_transformada_LL(1).txt](gramatica_transformada_LL(1).txt) - Arquivo contendo a gramatica transformada para uso no <b>parser</b>.

### Rodando programa e testes

Requisitos: python 3.12.3 ou superior

Tanto o lexer quanto o parser aceitam um arquivo .txt ser passado com uma linguagem, se nenhum arquivo for passado um codigo padrão será usado.

<b>O arquivo deve estar na mesma pasta que o programa.</b>

- Passando um arquivo como agumento:

```bash
$ python lexer.py nome_do_arquivo
```

#### Testes

- Lexer com arquivo de entrada correta, sem erros.

```bash
$ python lexer.py input_lexico_ok.txt
```
- Lexer com arquivo de entrada incorreto, com erros

```bash
$ python lexer.py input_lexico_bad.txt
```

- Parser com arquivo com pelo menos 50 linhas, sem erros léxicos e sem erros sintáticos.

```bash
$ python parser.py programa_lsi_50.txt
```

- 3 Testes sem erros léxicos, mas contendo erro sintático.

ponto e virgula faltando
```bash
$ python parser.py err1_missing_semicolon.txt
```
abrir chaves sem fechar
```bash
$ python parser.py err2_missing_brace.txt
```

expressao usada de forma errada
```bash
$ python parser.py err3_bad_expression.txt
```