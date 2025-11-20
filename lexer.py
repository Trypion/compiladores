from dataclasses import dataclass
from typing import List
from typing import Optional

KEYWORDS = {
    "if": "IF",
    "else": "ELSE",
    "int": "INT",
    "return": "RETURN",
    "def": "DEF",
    "print": "PRINT",
}

SINGLE_CHAR_TOKENS = {
    '+': 'PLUS',
    '-': 'MINUS',
    '*': 'MULTIPLY',
    '/': 'DIVIDE',
    '(': 'LPAREN',
    ')': 'RPAREN',
    '{': 'LBRACE',
    '}': 'RBRACE',
    ',': 'COMMA',
    ';': 'SEMICOLON',
    '=': 'ASSIGN',
    ">": "GT",
    "<": "LT",
}


TWO_CHAR_TOKENS = {
    '==': 'EQ',
    '!=': 'NEQ',
    '>=': 'GTE',
    '<=': 'LTE',
}

@dataclass
class Token:
    type: str
    value: any
    line: int
    col: int
    
class Lexer:
    def __init__(self, text):
        self.text = text  
        self.pos = 0
        self.line = 1
        self.col = 1
        # Tabela de símbolos inicializada com palavras-chave
        self.symbtable = dict(KEYWORDS)

    def peek(self) -> Optional[str]:
        return self.text[self.pos] if self.pos < len(self.text) else None
      
    def get_char(self):
        char = self.peek()
        self.pos += 1
        if char == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return char

    # ======= scans ==========
    def scan_number(self) -> Token:
        start_col = self.col
        num_str = ''
        while (char := self.peek()) is not None and char.isdigit():
            num_str += self.get_char()
        return Token(type='NUM', value=int(num_str), line=self.line, col=start_col)
    
    def scan_keyword_or_identifier(self) -> Token:
        start_col = self.col
        id_str = ''
        while (char := self.peek()) is not None and (char.isalnum() or char == '_'):
            id_str += self.get_char()
        token_type = self.symbtable.get(id_str, 'ID')
        
        # Se for palavra-chave, já está na tabela de símbolos
        # Senão, adiciona o identificador à tabela de símbolos
        if token_type == 'ID' and id_str not in self.symbtable:
            self.symbtable[id_str] = 'ID'

        return Token(type=token_type, value=id_str, line=self.line, col=start_col)
    
    def scan_whitespace(self):
        while (char := self.peek()) is not None and char.isspace():
            self.get_char()
    
    def scan_operator(self) -> Token:
        """
        Diagrama de transição para operadores de 1 ou 2 caracteres.
        """
        start_col = self.col
        first_char = self.get_char()
        
        # Tenta formar um token de dois caracteres
        if (next_char := self.peek()) is not None:
            two_char = first_char + next_char
            if two_char in TWO_CHAR_TOKENS:
                self.get_char()  # Consome o segundo caractere
                return Token(type=TWO_CHAR_TOKENS[two_char], value=two_char, 
                           line=self.line, col=start_col)
        
        # Se não for token de 2 chars, retorna token de 1 char
        if first_char in SINGLE_CHAR_TOKENS:
            return Token(type=SINGLE_CHAR_TOKENS[first_char], value=first_char,
                       line=self.line, col=start_col)
        
        # Caractere desconhecido
        return Token(type='ERROR', value=first_char, line=self.line, col=start_col)

    def tokenize(self) -> List[Token]:
        """
        Analisador léxico principal.
        Implementa diagramas de transição para:
        - Números (NUM)
        - Identificadores (ID) e palavras-chave
        - Operadores (SINGLE_CHAR e TWO_CHAR)
        """
        tokens = []
        
        while self.pos < len(self.text):
            char = self.peek()
            
            # Ignora espaços em branco
            if char.isspace():
                self.scan_whitespace()
                continue
            
            # Diagrama de transição para números
            # Estado inicial -> [0-9] -> Estado NUM
            if char.isdigit():
                tokens.append(self.scan_number())
                continue
            
            # Diagrama de transição para identificadores/palavras-chave
            # Estado inicial -> [a-zA-Z_] -> Estado ID
            # Implementa "maximal munch": continua lendo enquanto for alfanumérico
            if char.isalpha() or char == '_':
                tokens.append(self.scan_keyword_or_identifier())
                continue
            
            # Diagrama de transição para operadores
            # Verifica primeiro tokens de 2 caracteres, depois de 1
            if char in SINGLE_CHAR_TOKENS or char == '!':
                tokens.append(self.scan_operator())
                continue
            
            # Caractere inválido
            tokens.append(Token(type='ERROR', value=char, line=self.line, col=self.col))
            self.get_char()
        
        # Adiciona token EOF (End Of File)
        tokens.append(Token(type='EOF', value=None, line=self.line, col=self.col))
        return tokens
            


if __name__ == '__main__':
    
    #Exemplos de uso do analisador léxico
    
    with open("entrada_correta.txt", "r") as f:
        code_correct = f.read()
    
    lexer_correct = Lexer(code_correct)
    tokens_correct = lexer_correct.tokenize()

    print("=" * 60)
    print("ANALISADOR LÉXICO - Tokens Reconhecidos")
    print("=" * 60)
    print(f"{'Token Type':<15} {'Value':<20} {'Line':<6} {'Col':<6}")
    print("-" * 60)
    
    for token in tokens_correct:
        value_str = str(token.value) if token.value is not None else ''
        print(f"{token.type:<15} {value_str:<20} {token.line:<6} {token.col:<6}")
    
    print("=" * 60)
    print(f"\nTotal de tokens: {len(tokens_correct)}")
    
    # Mostra a tabela de símbolos
    print("\n" + "=" * 60)
    print("TABELA DE SÍMBOLOS (Palavras-chave)")
    print("=" * 60)
    for key, value in lexer_correct.symbtable.items():
        print(f"{key:<20} -> {value}")
    print("=" * 60)

    #Entrada com erros léxicos

    with open("entrada_incorreta.txt", "r") as f:
        code_incorrect = f.read()
    
    lexer_incorrect = Lexer(code_incorrect)
    tokens_incorrect = lexer_incorrect.tokenize()

    print("=" * 60)
    print("ANALISADOR LÉXICO - Tokens Reconhecidos")
    print("=" * 60)
    print(f"{'Token Type':<15} {'Value':<20} {'Line':<6} {'Col':<6}")
    print("-" * 60)
    
    for token in tokens_incorrect:
        value_str = str(token.value) if token.value is not None else ''
        print(f"{token.type:<15} {value_str:<20} {token.line:<6} {token.col:<6}")
    
    print("=" * 60)
    print(f"\nTotal de tokens: {len(tokens_incorrect)}")
    
    # Mostra a tabela de símbolos
    print("\n" + "=" * 60)
    print("TABELA DE SÍMBOLOS (Palavras-chave)")
    print("=" * 60)
    for key, value in lexer_incorrect.symbtable.items():
        print(f"{key:<20} -> {value}")
    print("=" * 60)
