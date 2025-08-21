import ply.lex as lex

# Lista de tokens
tokens = (
    'ID', 'NUM',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
    'LPAREN', 'RPAREN',
    'ASSIGN',
    'STRING',
    'DOT',
    'COMMA'
)

# Palavras reservadas
reserved = {
    'leia': 'LEIA',
    'escreva': 'ESCREVA',
    'declare': 'DECLARE',   # novo
}

tokens = tokens + tuple(reserved.values())

# Regras regulares para tokens simples
t_PLUS    = r'\+'
t_MINUS   = r'-'
t_TIMES   = r'\*'
t_DIVIDE  = r'/'
t_LPAREN  = r'\('
t_RPAREN  = r'\)'
t_ASSIGN  = r':='
t_STRING  = r'\".*?\"'
t_DOT = r'\.'
t_COMMA = r','

# Números reais
def t_NUM(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value)
    return t

# Identificadores + palavras reservadas
def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    if t.value in reserved:
        t.type = reserved[t.value]
    return t

# Ignorar espaços e tabulações
t_ignore = ' \t'

# Contar linhas
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

# Mensagem de erro
def t_error(t):
    print(f"Caractere inválido: {t.value[0]}")
    t.lexer.skip(1)

lexer = lex.lex()
