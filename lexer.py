import ply.lex as lex

# ===== Tokens =====
tokens = (
    'ID', 'NUM', 'STRING',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
    'LPAREN', 'RPAREN',
    'ASSIGN', 'DOT', 'COMMA',
    # relacionais (2-chars antes!)
    'LE', 'GE', 'EQ', 'NE', 'LT', 'GT',
    'SEMI'  # para ; no for
)

# ===== Palavras reservadas =====
reserved = {
    'leia'   : 'LEIA',
    'escreva': 'ESCREVA',
    'declare': 'DECLARE',
    'if'     : 'IF',
    'else'   : 'ELSE',
    'while'  : 'WHILE',
    'do'     : 'DO',
    'for'    : 'FOR',
    'true'   : 'TRUE',
    'false'  : 'FALSE',
}
tokens = tokens + tuple(reserved.values())

# ===== Regras simples =====
t_PLUS   = r'\+'
t_MINUS  = r'-'
t_TIMES  = r'\*'
t_DIVIDE = r'/'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_ASSIGN = r':='
t_DOT    = r'\.'
t_COMMA  = r','
t_SEMI   = r';'

# Relacionais (2-char primeiros!)
t_LE = r'<='
t_GE = r'>='
t_EQ = r'=='
t_NE = r'!='
t_LT = r'<'
t_GT = r'>'

# String
t_STRING = r'\".*?\"'

# Números: int OU float (dois tipos numéricos)
def t_NUM(t):
    r'\d+(\.\d+)?'
    if '.' in t.value:
        t.value = float(t.value)
    else:
        t.value = int(t.value)
    return t

# Identificadores / reservadas
def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    if t.value in reserved:
        t.type = reserved[t.value]
    return t

# Ignorar espaços/tabs
t_ignore = ' \t'

# Nova linha
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

# Erro léxico
def t_error(t):
    print(f"Caractere inválido: {t.value[0]}")
    t.lexer.skip(1)

lexer = lex.lex()
