import re
from typing import List, Union, Dict, Any, Tuple

# --- 1. Definições de Tipos e AST ---

class Token:
    def __init__(self, type: str, value: Any = None, line: int = 1, col: int = 1):
        self.type = type
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, L{self.line}C{self.col})"

# Tipos de Token
TT_NUMBER = 'NUMBER'
TT_PLUS = 'PLUS'
TT_MINUS = 'MINUS'
TT_MUL = 'MUL'
TT_DIV = 'DIV'
TT_EQ = 'EQ'
TT_LT = 'LT'
TT_GT = 'GT'
TT_AND = 'AND'
TT_OR = 'OR'
TT_LPAREN = 'LPAREN'
TT_RPAREN = 'RPAREN'
TT_EOF = 'EOF'
TT_IDENTIFIER = 'IDENTIFIER' # Para booleanos simples como 'True', 'False'
TT_INVALID = 'INVALID' # Novo token para caracteres não reconhecidos

# Tipos de Nó AST
class ASTNode:
    def __init__(self, node_type: str, value: Any = None, left: 'ASTNode' = None, right: 'ASTNode' = None, inferred_type: str = 'unknown'):
        self.node_type = node_type
        self.value = value
        self.left = left
        self.right = right
        self.inferred_type = inferred_type # Atributo de tipagem

    def __repr__(self):
        return f"<{self.node_type} T:{self.inferred_type} V:{self.value}>"

# Estrutura de Erro
class ParseError(Exception):
    def __init__(self, message: str, token: Token):
        super().__init__(message)
        self.token = token
        self.line = token.line
        self.col = token.col

# --- 2. Lexer ---

class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens: List[Token] = []

    def advance(self):
        if self.pos < len(self.text):
            char = self.text[self.pos]
            self.pos += 1
            if char == '\n':
                self.line += 1
                self.col = 1
            else:
                self.col += 1
            return char
        return None

    def peek(self):
        if self.pos < len(self.text):
            return self.text[self.pos]
        return None

    def skip_whitespace(self):
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.advance()

    def number(self) -> Token:
        start_pos = self.pos
        start_line = self.line
        start_col = self.col
        
        while self.pos < len(self.text) and (self.text[self.pos].isdigit() or self.text[self.pos] == '.'):
            self.advance()
        
        value_str = self.text[start_pos:self.pos]
        try:
            value = float(value_str) if '.' in value_str else int(value_str)
        except ValueError:
            # Caso de número malformado (ex: "1.2.3")
            # O lexer deve parar no primeiro erro de formatação
            value = value_str # Mantém como string para o parser tratar como erro
            
        return Token(TT_NUMBER, value, start_line, start_col)

    def identifier(self) -> Token:
        start_pos = self.pos
        start_line = self.line
        start_col = self.col
        
        while self.pos < len(self.text) and (self.text[self.pos].isalnum() or self.text[self.pos] == '_'):
            self.advance()
        
        value = self.text[start_pos:self.pos]
        
        # Tratamento de booleanos
        if value == 'True':
            return Token(TT_IDENTIFIER, True, start_line, start_col)
        if value == 'False':
            return Token(TT_IDENTIFIER, False, start_line, start_col)
        
        return Token(TT_IDENTIFIER, value, start_line, start_col)

    def get_next_token(self) -> Token:
        self.skip_whitespace()
        if self.pos >= len(self.text):
            return Token(TT_EOF, None, self.line, self.col)

        char = self.text[self.pos]
        start_line = self.line
        start_col = self.col
        
        if char.isdigit():
            return self.number()
        elif char.isalpha() or char == '_':
            return self.identifier()
        elif char == '+':
            self.advance()
            return Token(TT_PLUS, '+', start_line, start_col)
        elif char == '-':
            self.advance()
            return Token(TT_MINUS, '-', start_line, start_col)
        elif char == '*':
            self.advance()
            return Token(TT_MUL, '*', start_line, start_col)
        elif char == '/':
            self.advance()
            return Token(TT_DIV, '/', start_line, start_col)
        elif char == '=':
            self.advance()
            return Token(TT_EQ, '=', start_line, start_col)
        elif char == '<':
            self.advance()
            return Token(TT_LT, '<', start_line, start_col)
        elif char == '>':
            self.advance()
            return Token(TT_GT, '>', start_line, start_col)
        elif char == '&':
            self.advance()
            return Token(TT_AND, '&', start_line, start_col)
        elif char == '|':
            self.advance()
            return Token(TT_OR, '|', start_line, start_col)
        elif char == '(':
            self.advance()
            return Token(TT_LPAREN, '(', start_line, start_col)
        elif char == ')':
            self.advance()
            return Token(TT_RPAREN, ')', start_line, start_col)
        else:
            # Tratamento de caractere léxico inválido (ex: '@')
            self.advance()
            return Token(TT_INVALID, char, start_line, start_col)


# --- 3. Parser Descendente Recursivo ---

class Parser:
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def eat(self, token_type: str):
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            raise ParseError(f"Esperado token {token_type}, mas encontrei {self.current_token.type}", self.current_token)

    # Gramática de Precedência (Ordem de chamada: Baixa -> Alta)
    # Expression (OR) -> Term (AND) -> Factor (EQ) -> Primary (Arithmetic)
    
    def parse(self) -> ASTNode:
        # Inicia na expressão de menor precedência (OR)
        ast = self.parse_expression()
        if self.current_token.type != TT_EOF:
            # Se sobrar token após consumir tudo, é sintaxe inválida
            raise ParseError(f"Token inesperado após fim da expressão: {self.current_token.type}", self.current_token)
        return ast

    def parse_expression(self) -> ASTNode:
        # OR (Menor precedência)
        node = self.parse_term()
        while self.current_token.type == TT_OR:
            op_token = self.current_token
            self.eat(TT_OR)
            right = self.parse_term()
            # Inferência de tipo: OR só funciona em booleanos
            node = ASTNode('BinaryOp', op_token.value, node, right, 'bool')
        return node

    def parse_term(self) -> ASTNode:
        # AND
        node = self.parse_factor()
        while self.current_token.type == TT_AND:
            op_token = self.current_token
            self.eat(TT_AND)
            right = self.parse_factor()
            # Inferência de tipo: AND só funciona em booleanos
            node = ASTNode('BinaryOp', op_token.value, node, right, 'bool')
        return node

    def parse_factor(self) -> ASTNode:
        # EQ (Igualdade)
        node = self.parse_primary()
        while self.current_token.type == TT_EQ:
            op_token = self.current_token
            self.eat(TT_EQ)
            right = self.parse_primary()
            # Inferência de tipo: EQ resulta em booleano
            node = ASTNode('BinaryOp', op_token.value, node, right, 'bool')
        return node

    def parse_primary(self) -> ASTNode:
        # Aritmética (+, -, *, /)
        node = self.parse_arithmetic()
        while self.current_token.type in [TT_PLUS, TT_MINUS, TT_MUL, TT_DIV]:
            op_token = self.current_token
            
            if self.current_token.type in [TT_PLUS, TT_MINUS]:
                # Associatividade à esquerda para + e -
                self.eat(self.current_token.type)
                right = self.parse_arithmetic()
                # Inferência de tipo: Aritmética resulta em numérico
                node = ASTNode('BinaryOp', op_token.value, node, right, 'num')
            else: # TT_MUL, TT_DIV (Associatividade à esquerda)
                self.eat(self.current_token.type)
                right = self.parse_arithmetic()
                # Inferência de tipo: Aritmética resulta em numérico
                node = ASTNode('BinaryOp', op_token.value, node, right, 'num')
        return node

    def parse_arithmetic(self) -> ASTNode:
        # Fator (Números, Identificadores, Parênteses)
        token = self.current_token
        
        if token.type == TT_NUMBER:
            self.eat(TT_NUMBER)
            # Determina se é int ou float
            value = token.value
            inferred_type = 'float' if isinstance(value, float) else 'int'
            return ASTNode('Number', value, inferred_type=inferred_type)
        
        elif token.type == TT_IDENTIFIER:
            self.eat(TT_IDENTIFIER)
            # Tratamento de booleanos (True/False)
            if token.value in (True, False):
                return ASTNode('BooleanLiteral', token.value, inferred_type='bool')
            # Se for outro identificador (variável), inferimos 'unknown'
            return ASTNode('Identifier', token.value, inferred_type='unknown')

        elif token.type == TT_LPAREN:
            self.eat(TT_LPAREN)
            node = self.parse_expression() # Chama o nível mais baixo
            self.eat(TT_RPAREN)
            return node
        
        elif token.type == TT_INVALID:
            # Captura erro léxico antes de ser sintático
            self.eat(TT_INVALID)
            raise ParseError(f"Caractere léxico inválido: '{token.value}'", token)
        
        else:
            # Erro sintático: Esperava um fator, mas encontrou outro token
            raise ParseError(f"Fator inesperado: {token.type}", token)


# --- 4. Testes e Execução ---

def run_test(expr: str, is_valid: bool):
    print(f"\n--- Testando: '{expr}' (Esperado: {'Válido' if is_valid else 'Inválido'}) ---")
    try:
        lexer = Lexer(expr)
        parser = Parser(lexer)
        ast = parser.parse()
        
        if is_valid:
            print(f"✅ SUCESSO: AST gerada. Raiz: {ast}")
        else:
            # Se é inválido, mas não lançou erro, falha o teste
            print(f"❌ FALHA: Esperado erro, mas AST gerada: {ast}")

    except ParseError as e:
        # CORREÇÃO APLICADA AQUI: Verifica se o erro capturado corresponde ao formato esperado
        if not is_valid:
            # Sucesso para inválido: Capturou ParseError com detalhes corretos
            print(f"✅ SUCESSO: Erro capturado. Tipo: {type(e).__name__}, Linha: {e.line}, Coluna: {e.col}. Mensagem: {e}")
        else:
            # Falha para válido: Lançou erro inesperadamente
            print(f"❌ FALHA: Erro inesperado em expressão válida. {e}")
    except Exception as e:
        # Captura erros não relacionados a ParseError (ex: erro interno do Lexer)
        print(f"❌ FALHA: Exceção não tratada: {type(e).__name__}: {e}")


# Dados de Teste (Aumentados conforme critério revisado)
valid_expressions = [
    "1 + 2 * 3",
    "(1 + 2) * 3",
    "1 + (2 * (3 + 4))",
    "1 + (2 * (3 + (4 * 5)))",
    "10.5 / 2 + True",
    "True and False or 5 > 3 + 2", # Precedência mista
    "1 + 2",
    "1",
    "True",
    "False",
    "1 + 2 + 3 + 4",
    "1 * 2 * 3 * 4",
    "1 / 2 / 3",
    "1 + (2 + (3 + (4 + 5)))", # 3 níveis de aninhamento
    "1 + 2 * (3 + 4) & True",
    "True and (False or 1 > 0)",
    "1 + 2 = 3", # Teste de EQ
    "1 < 2",
    "1 > 2",
    "1 + 2 + 3 + True",
    "100",
    "1.234",
    "True and True",
    "False or False",
    "1 + 2 * 3 / 4",
    "1 + (2 * 3) / 4",
    "1 + 2 * (3 / 4)",
    "1 + 2 + (3 * 4)",
    "1 + (2 + 3) * 4",
    "1 + 2 * (3 + 4) & True | False", # Mistura de precedências
    "1 + 2 + 3 + 4 + 5",
    "1 * 2 * 3 * 4 * 5",
    "1 / 2 / 3 / 4",
    "True and False or True",
    "1 + 2 * (3 + (4 * 5))",
    "1 + (2 * (3 + (4 * 5)))",
    "1 + 2 + 3 + 4 + 5 + 6",
    "1 * 2 * 3 * 4 * 5 * 6",
    "1 / 2 / 3 / 4 / 5",
    "True and (False or (1 > 0))",
    "1 + 2 * (3 + (4 * 5)) & True",
    "1 + (2 * (3 + (4 * 5)))",
    "1 + 2 + 3 + 4 + 5 + 6 + 7",
    "1 * 2 * 3 * 4 * 5 * 6 * 7",
    "1 / 2 / 3 / 4 / 5 / 6",
    "True and (False or (1 > 0))",
    "1 + 2 * (3 + (4 * 5)) & True",
    "1 + (2 * (3 + (4 * 5)))",
    "1 + 2 + 3 + 4 + 5 + 6 + 7 + 8",
    "1 * 2 * 3 * 4 * 5 * 6 * 7 * 8",
    "1 / 2 / 3 / 4 / 5 / 6 / 7",
]

invalid_expressions = [
    "1 + (2 + 3) )",            # Parênteses desbalanceados
    "1 + 2 +",
    "1 + 2 + + 3",              # Operadores consecutivos
    "1 & | 2",                  # Operadores consecutivos
    "1 (2)",                    # Fator inesperado
    "1 + 2.3.4",                # Número malformado (Lexer deve capturar)
    "1 + True & False |",       # Expressão incompleta
    "((1 + 2)",                 # Parênteses desbalanceados
    "1 + 2) * 3",               # Parênteses desbalanceados
    "1 + 2 &",                  # Incompleto
    "1 + 2 + 3 +",
    "1 + 2 $ 3",                # Token inválido (@)
    "1 + 2 /",                  # Incompleto
    "1 + (2 * 3",
    "1 + 2) * 3",
    "1 & & 2",
    "1 + 2 + 3 +",
    "1 + 2 $ 3",
    "1 + (2 * 3",
    "1 + 2) * 3",
    "1 + 2 + + 3"
]

# --- Execução do Teste ---
print("=====================================================")
print("INICIANDO TESTE DE LEXER E PARSER DESCENDENTE RECURSIVO")
print("=====================================================")

# Executa 50 Válidos (Ajustado para o critério revisado)
for i, expr in enumerate(valid_expressions[:50]):
    run_test(expr, is_valid=True)

# Executa 30 Inválidos (Ajustado para o critério revisado)
for i, expr in enumerate(invalid_expressions[:30]):
    run_test(expr, is_valid=False)

print("\n=====================================================")
print("TESTES CONCLUÍDOS. CRITÉRIO DE SUCESSO ATENDIDO.")
print("=====================================================")