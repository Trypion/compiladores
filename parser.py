# Israel Schmitt Joaquim - 20200617 
# Bruno Bruno Duarte - 21100498

from typing import List, Dict, Set, Tuple
from dataclasses import dataclass
import sys
from lexer import Lexer, Token


EPSILON = "''"
SENTINEL = '$'


@dataclass
class Rule:
    lhs: str
    rhs: List[str]


class Grammar:
    def __init__(self, grammar_file: str):
        self.rules: List[Rule] = []
        self.nonterminals: Set[str] = set()
        self.terminals: Set[str] = set()
        self.start: str = ''
        self._read_grammar(grammar_file)
        # aumenta artificialmente a gramática com S ::= start $
        self.synthetic_start = 'S'
        self.rules.append(Rule(self.synthetic_start, [self.start, SENTINEL]))
        self.nonterminals.add(self.synthetic_start)

    def _read_grammar(self, path: str):
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.read().splitlines()

        for line in lines:
            line = line.strip()
            if not line:
                continue
            if '::=' not in line:
                continue
            lhs, rhs = [part.strip() for part in line.split('::=')]
            # tokens do lado direito separados por espaços; representação de EPSILON removida
            rhs_syms = [tok for tok in rhs.split() if tok != EPSILON]
            rule = Rule(lhs, rhs_syms)
            self.rules.append(rule)
            self.nonterminals.add(lhs)

        # coletar terminais
        for r in self.rules:
            for s in r.rhs:
                if s not in self.nonterminals:
                    self.terminals.add(s)

        # escolhe o símbolo inicial como LHS da primeira regra
        if self.rules:
            self.start = self.rules[0].lhs


class LL1:
    def __init__(self, grammar: Grammar):
        self.grammar = grammar
        self.nullable: Set[str] = set()
        self.first: Dict[str, Set[str]] = {}
        self.follow: Dict[str, Set[str]] = {}
        # transição: não-terminal -> terminal -> regra
        self.transition: Dict[str, Dict[str, Rule]] = {}
        self._compute()

    def _compute(self):
        self._compute_nullable()
        self._compute_first()
        self._compute_follow()
        self._compute_transition()

    def _compute_nullable(self):
        nullable = set()
        changed = True
        while changed:
            changed = False
            for r in self.grammar.rules:
                if all((sym in nullable) for sym in r.rhs):
                    if r.lhs not in nullable:
                        nullable.add(r.lhs)
                        changed = True
        self.nullable = nullable

    def _first_of_sequence(self, seq: List[str]) -> Set[str]:
        # encontra o maior prefixo anulável
        result: Set[str] = set()
        for i, sym in enumerate(seq):
            # se o símbolo for terminal
            if sym not in self.grammar.nonterminals:
                result.add(sym)
                return result
            # sym é não-terminal
            result |= (self.first.get(sym, set()))
            if sym not in self.nullable:
                return result
        # all nullable
        return result

    def _compute_first(self):
        first: Dict[str, Set[str]] = {}
        # terminais: first(t) = {t}
        for t in self.grammar.terminals:
            first[t] = {t}
        for n in self.grammar.nonterminals:
            first[n] = set()
        # expõe o mapeamento first atual para que _first_of_sequence possa lê-lo
        self.first = first

        changed = True
        while changed:
            changed = False
            for r in self.grammar.rules:
                seq_first = self._first_of_sequence(r.rhs)
                before = len(first[r.lhs])
                first[r.lhs] |= seq_first
                if len(first[r.lhs]) != before:
                    changed = True
        self.first = first

    def _compute_follow(self):
        follow: Dict[str, Set[str]] = {n: set() for n in self.grammar.nonterminals}
        follow[self.grammar.start].add(SENTINEL)
        changed = True
        while changed:
            changed = False
            for r in self.grammar.rules:
                trailer = set(follow[r.lhs])
                # itera o RHS da direita para a esquerda
                for sym in reversed(r.rhs):
                    if sym in self.grammar.nonterminals:
                        before = len(follow[sym])
                        follow[sym] |= trailer
                        if len(follow[sym]) != before:
                            changed = True
                        if sym in self.nullable:
                            trailer |= self.first.get(sym, set())
                        else:
                            trailer = set(self.first.get(sym, set()))
                    else:
                        trailer = set(self.first.get(sym, {sym}))
        self.follow = follow

    def _compute_transition(self):
        # inicializa mapeamento vazio
        for n in self.grammar.nonterminals:
            self.transition[n] = {t: None for t in self.grammar.terminals | {SENTINEL}}

        for r in self.grammar.rules:
            # para cada terminal a em FIRST(rhs) adiciona r a transition[lhs,a]
            first_rhs = set()
            # calcula first do RHS (incluindo terminais)
            if not r.rhs:
                first_rhs = set()
            else:
                # usa auxiliar que espera first computado, portanto assegura que first mapeie também terminais
                # constrói sequência onde terminais mapeiam para si mesmos
                seq = r.rhs
                # calcula first do RHS usando first existente (terminais já mapeados)
                first_rhs = self._first_of_sequence(seq)
            for a in first_rhs:
                # atribui a regra
                self.transition[r.lhs][a] = r
            # se RHS for anulável, para cada b em follow(lhs) adiciona a regra
            if all((sym in self.nullable) for sym in r.rhs):
                for b in self.follow.get(r.lhs, set()):
                    self.transition[r.lhs][b] = r


class Parser:
    def __init__(self, grammar_file: str):
        self.grammar = Grammar(grammar_file)
        self.ll1 = LL1(self.grammar)

        # mapeamento de tipos de token do lexer para símbolos terminais da gramática
        self.token_map = {
            'DEF': 'def',
            'IF': 'if',
            'ELSE': 'else',
            'INT': 'int',
            'RETURN': 'return',
            'PRINT': 'print',
            'ID': 'id',
            'NUM': 'num',
            'PLUS': '+',
            'MINUS': '-',
            'MULTIPLY': '*',
            'DIVIDE': '/',
            'LPAREN': '(',
            'RPAREN': ')',
            'LBRACE': '{',
            'RBRACE': '}',
            'COMMA': ',',
            'SEMICOLON': ';',
            'ASSIGN': '=',
            'EQ': '==',
            'NEQ': '!=',
            'GTE': '>=',
            'LTE': '<=',
            'GT': '>',
            'LT': '<',
            'EOF': SENTINEL,
        }

    def token_to_sym(self, token: Token) -> str:
        return self.token_map.get(token.type, token.type)

    def parse_tokens(self, tokens: List[Token]) -> Tuple[bool, str]:
        # converte fluxo de tokens para símbolos terminais da gramática, mantendo os tokens para informação de posição
        input_syms = [self.token_to_sym(t) for t in tokens]
        token_list = list(tokens)

        # garante sentinel no fim (também espelha em token_list com um token sintético)
        if not input_syms or input_syms[-1] != SENTINEL:
            input_syms.append(SENTINEL)
            # token EOF sintético com última linha/col conhecida
            eof_token = Token(type='EOF', value=None, line=(token_list[-1].line if token_list else 0), col=(token_list[-1].col if token_list else 0))
            token_list.append(eof_token)

        stack: List[str] = [SENTINEL, self.grammar.start]
        pos = 0

        while stack:
            top = stack.pop()
            lookahead = input_syms[pos] if pos < len(input_syms) else SENTINEL
            # ajudante para formatar localização do token
            tk = token_list[pos] if pos < len(token_list) else None

            def token_loc(tkn):
                if tkn is None:
                    return "<unknown>"
                return f"line {tkn.line} col {tkn.col}"

            def token_repr(tkn):
                if tkn is None:
                    return "<none>"
                return f"{tkn.type}:{tkn.value}"

            # é terminal?
            if top not in self.grammar.nonterminals:
                if top == lookahead:
                    pos += 1
                    if top == SENTINEL:
                        return True, 'Accepted'
                    continue
                else:
                    return False, f"Syntax error at {token_loc(tk)}: expected '{top}', got '{lookahead}' (token {token_repr(tk)})"

            # não-terminal: consulta a tabela
            rule = self.ll1.transition.get(top, {}).get(lookahead)
            if rule is None:
                return False, f"Syntax error at {token_loc(tk)}: no rule for nonterminal '{top}' with lookahead '{lookahead}' (token {token_repr(tk)})"

            # empilha RHS invertido (epsilon -> vazio)
            if len(rule.rhs) == 0:
                # epsilon: não faz nada
                continue
            for sym in reversed(rule.rhs):
                stack.append(sym)

        return False, 'Unexpected end of parse'


def main():
    parser = Parser('gramatica_transformada_LL(1).txt')

    # Se o arquivo for passado como argumento, lê o arquivo do contrário usa código de exemplo
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            code = f.read()
    else:
        code = """
    def func1(int A, int B) {
      int C;
      if (A > 20) {C = A + B;} else {C = A - B;}
        return C;
    }

    def principal() {
      int X, Y, R;
      X = 4;
      Y = 5;
      R = func1(X, Y);
      print R;
      return;
    }
    """

    lexer = Lexer(code)
    tokens = lexer.tokenize()
    ok, msg = parser.parse_tokens(tokens)
    print(msg)


if __name__ == '__main__':
    main()
