declared = set()
import ply.yacc as yacc
from lexer import tokens

# Tabela de símbolos
symbol_table = {}

# Precedência (ordem dos operadores)
precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
)

# Gramática
def p_program(p):
    '''program : commands'''
    p[0] = p[1]

def p_commands_multiple(p):
    '''commands : commands command
                | command'''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]

def p_command_assign(p):
    '''command : ID ASSIGN expression DOT'''
    symbol_table[p[1]] = p[3]
    p[0] = f"{p[1]} := {p[3]}"

def p_command_print_expr(p):
    '''command : ESCREVA LPAREN expression RPAREN DOT'''
    print(p[3])
    p[0] = "print expr"

def p_command_print_id(p):
    '''command : ESCREVA LPAREN ID RPAREN DOT'''
    if p[3] in symbol_table:
        print(symbol_table[p[3]])
    else:
        print(f"Erro: variável {p[3]} não declarada.")
    p[0] = "print id"

def p_command_print_string(p):
    '''command : ESCREVA LPAREN STRING RPAREN DOT'''
    print(p[3][1:-1])  # remove aspas
    p[0] = "print string"

def p_command_input(p):
    '''command : LEIA LPAREN ID RPAREN DOT'''
    val = input(f"Digite valor para {p[3]}: ")
    try:
        symbol_table[p[3]] = float(val)
    except ValueError:
        symbol_table[p[3]] = val
    p[0] = "input"

def p_command_declare_single(p):
    '''command : DECLARE ID DOT'''
    declared.add(p[2])

def p_command_declare_list(p):
    '''command : DECLARE id_list DOT'''
    pass  # já foi adicionada na id_list

def p_id_list_first(p):
    '''id_list : ID'''
    declared.add(p[1])

def p_id_list_more(p):
    '''id_list : id_list COMMA ID'''
    declared.add(p[3])

def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression'''
    if p[2] == '+': p[0] = p[1] + p[3]
    elif p[2] == '-': p[0] = p[1] - p[3]
    elif p[2] == '*': p[0] = p[1] * p[3]
    elif p[2] == '/': p[0] = p[1] / p[3]

def p_expression_num(p):
    '''expression : NUM'''
    p[0] = p[1]

def p_expression_id(p):
    '''expression : ID'''
    if p[1] in symbol_table:
        p[0] = symbol_table[p[1]]
    else:
        print(f"Erro: variável {p[1]} não declarada.")
        p[0] = 0

def p_expression_group(p):
    '''expression : LPAREN expression RPAREN'''
    p[0] = p[2]

# Erros
def p_error(p):
    if p:
        print(f"Erro de sintaxe no token {p.value}")
    else:
        print("Erro de sintaxe no final da entrada")

parser = yacc.yacc()
