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
        # artificially augment grammar with S ::= start $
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
            # RHS tokens separated by whitespace; EPSILON representation removed
            rhs_syms = [tok for tok in rhs.split() if tok != EPSILON]
            rule = Rule(lhs, rhs_syms)
            self.rules.append(rule)
            self.nonterminals.add(lhs)

        # collect terminals (symbols that are not nonterminals)
        for r in self.rules:
            for s in r.rhs:
                if s not in self.nonterminals:
                    self.terminals.add(s)

        # choose start as LHS of first rule
        if self.rules:
            self.start = self.rules[0].lhs


class LL1:
    def __init__(self, grammar: Grammar):
        self.grammar = grammar
        self.nullable: Set[str] = set()
        self.first: Dict[str, Set[str]] = {}
        self.follow: Dict[str, Set[str]] = {}
        # transition: nonterminal -> terminal -> rule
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
        # find longest nullable prefix
        result: Set[str] = set()
        for i, sym in enumerate(seq):
            # if symbol is terminal
            if sym not in self.grammar.nonterminals:
                result.add(sym)
                return result
            # sym is nonterminal
            result |= (self.first.get(sym, set()))
            if sym not in self.nullable:
                return result
        # all nullable
        return result

    def _compute_first(self):
        first: Dict[str, Set[str]] = {}
        # terminals: first(t) = {t}
        for t in self.grammar.terminals:
            first[t] = {t}
        for n in self.grammar.nonterminals:
            first[n] = set()
        # expose current first mapping so _first_of_sequence can read it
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
                # iterate rhs right-to-left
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
        # initialize empty mapping
        for n in self.grammar.nonterminals:
            self.transition[n] = {t: None for t in self.grammar.terminals | {SENTINEL}}

        for r in self.grammar.rules:
            # for each terminal a in FIRST(rhs) add r to transition[lhs,a]
            first_rhs = set()
            # compute first of rhs (including terminals)
            if not r.rhs:
                first_rhs = set()
            else:
                # use helper that expects first computed, so ensure first maps terminals too
                # build sequence where terminals map to themselves
                seq = r.rhs
                # compute first of rhs using existing first (terminals in first mapping)
                first_rhs = self._first_of_sequence(seq)
            for a in first_rhs:
                # assign rule
                self.transition[r.lhs][a] = r
            # if rhs nullable, for each b in follow(lhs) add rule
            if all((sym in self.nullable) for sym in r.rhs):
                for b in self.follow.get(r.lhs, set()):
                    self.transition[r.lhs][b] = r


class Parser:
    def __init__(self, grammar_file: str):
        self.grammar = Grammar(grammar_file)
        self.ll1 = LL1(self.grammar)

        # mapping from lexer token types to grammar terminal strings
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
        # convert token stream to grammar terminal symbols, but keep tokens for position info
        input_syms = [self.token_to_sym(t) for t in tokens]
        token_list = list(tokens)

        # ensure sentinel at end (also mirror in token_list with a synthetic token)
        if not input_syms or input_syms[-1] != SENTINEL:
            input_syms.append(SENTINEL)
            # synthetic EOF token with last known line/col
            eof_token = Token(type='EOF', value=None, line=(token_list[-1].line if token_list else 0), col=(token_list[-1].col if token_list else 0))
            token_list.append(eof_token)

        stack: List[str] = [SENTINEL, self.grammar.start]
        pos = 0

        while stack:
            top = stack.pop()
            lookahead = input_syms[pos] if pos < len(input_syms) else SENTINEL
            # helper to format token location
            tk = token_list[pos] if pos < len(token_list) else None

            def token_loc(tkn):
                if tkn is None:
                    return "<unknown>"
                return f"line {tkn.line} col {tkn.col}"

            def token_repr(tkn):
                if tkn is None:
                    return "<none>"
                return f"{tkn.type}:{tkn.value}"

            # terminal?
            if top not in self.grammar.nonterminals:
                if top == lookahead:
                    pos += 1
                    if top == SENTINEL:
                        return True, 'Accepted'
                    continue
                else:
                    return False, f"Syntax error at {token_loc(tk)}: expected '{top}', got '{lookahead}' (token {token_repr(tk)})"

            # nonterminal: consult table
            rule = self.ll1.transition.get(top, {}).get(lookahead)
            if rule is None:
                return False, f"Syntax error at {token_loc(tk)}: no rule for nonterminal '{top}' with lookahead '{lookahead}' (token {token_repr(tk)})"

            # push RHS reversed (epsilon -> empty)
            if len(rule.rhs) == 0:
                # epsilon: do nothing
                continue
            for sym in reversed(rule.rhs):
                stack.append(sym)

        return False, 'Unexpected end of parse'


def main():
    parser = Parser('gramatica_transformada_LL(1).txt')

    # if a filename is provided, parse its contents; otherwise use example from lexer
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            code = f.read()
    else:
        # reuse sample in lexer main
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
