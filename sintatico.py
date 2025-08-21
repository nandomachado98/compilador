import ply.yacc as yacc
from lexer import tokens

start = 'command'

symbol_table = {}
declared = set()

precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
)

# ---------- helpers ----------
def thunk(fn):
    def _t(): return fn()
    return _t

def as_bool(v):
    if isinstance(v, bool): return v
    if isinstance(v, (int, float)): return v != 0
    if isinstance(v, str): return v.lower() == 'true'
    return bool(v)

def _assign(name, value_th):
    if name not in declared:
        print(f"Erro: variável {name} não declarada.")
        return
    symbol_table[name] = value_th()

# ================== COMANDOS (retornam thunks) ==================

# declare a.
def p_command_declare_single(p):
    '''command : DECLARE ID DOT'''
    name = p[2]
    p[0] = thunk(lambda: declared.add(name))

# declare a, b, c.
def p_command_declare_list(p):
    '''command : DECLARE id_list DOT'''
    names = p[2]
    p[0] = thunk(lambda: [declared.add(n) for n in names])

def p_id_list_first(p):
    '''id_list : ID'''
    p[0] = [p[1]]

def p_id_list_more(p):
    '''id_list : id_list COMMA ID'''
    p[0] = p[1] + [p[3]]

# a := expr.
def p_command_assign(p):
    '''command : ID ASSIGN expression DOT'''
    name, expr_th = p[1], p[3]
    p[0] = thunk(lambda: _assign(name, expr_th))

# escreva(expr).
def p_command_print_expr(p):
    '''command : ESCREVA LPAREN expression RPAREN DOT'''
    expr_th = p[3]
    p[0] = thunk(lambda: print(expr_th()))

# escreva(id).
def p_command_print_id(p):
    '''command : ESCREVA LPAREN ID RPAREN DOT'''
    name = p[3]
    def _exec():
        if name not in declared:
            print(f"Erro: variável {name} não declarada.")
        else:
            print(symbol_table.get(name, 0))
    p[0] = thunk(_exec)

# escreva("texto").
def p_command_print_string(p):
    '''command : ESCREVA LPAREN STRING RPAREN DOT'''
    s = p[3][1:-1]
    p[0] = thunk(lambda: print(s))

# leia(a).
def p_command_input(p):
    '''command : LEIA LPAREN ID RPAREN DOT'''
    name = p[3]
    def _exec():
        if name not in declared:
            print(f"Erro: variável {name} não declarada.")
            return
        val = input(f"Digite valor para {name}: ")
        try:
            symbol_table[name] = float(val) if '.' in val else int(val)
        except ValueError:
            symbol_table[name] = val
    p[0] = thunk(_exec)

# if (cond) comando
def p_command_if(p):
    '''command : IF LPAREN boolexpr RPAREN command'''
    cond_th, then_cmd = p[3], p[5]
    p[0] = thunk(lambda: then_cmd() if as_bool(cond_th()) else None)

# if (cond) comando else comando
def p_command_if_else(p):
    '''command : IF LPAREN boolexpr RPAREN command ELSE command'''
    cond_th, then_cmd, else_cmd = p[3], p[5], p[7]
    p[0] = thunk(lambda: then_cmd() if as_bool(cond_th()) else else_cmd())

# while (cond) comando
def p_command_while(p):
    '''command : WHILE LPAREN boolexpr RPAREN command'''
    cond_th, body = p[3], p[5]
    def _exec():
        while as_bool(cond_th()):
            body()
    p[0] = thunk(_exec)

# do comando while (cond).
def p_command_do_while(p):
    '''command : DO command WHILE LPAREN boolexpr RPAREN DOT'''
    body, cond_th = p[2], p[5]
    def _exec():
        body()
        while as_bool(cond_th()):
            body()
    p[0] = thunk(_exec)

# for (init; cond; step) comando
# Ex.: for (a:=0; a<3; a:=a+1) escreva(a).
def p_command_for(p):
    '''command : FOR LPAREN for_init SEMI boolexpr SEMI for_step RPAREN command'''
    init_th, cond_th, step_th, body = p[3], p[5], p[7], p[9]
    def _exec():
        init_th()
        while as_bool(cond_th()):
            body()
            step_th()
    p[0] = thunk(_exec)

def p_for_init(p):
    '''for_init : ID ASSIGN expression
                | empty'''
    if len(p) == 2:
        p[0] = thunk(lambda: None)
    else:
        name, expr_th = p[1], p[3]
        p[0] = thunk(lambda: _assign(name, expr_th))

def p_for_step(p):
    '''for_step : ID ASSIGN expression
                | empty'''
    if len(p) == 2:
        p[0] = thunk(lambda: None)
    else:
        name, expr_th = p[1], p[3]
        p[0] = thunk(lambda: _assign(name, expr_th))

def p_empty(p):
    'empty :'
    p[0] = thunk(lambda: None)

# ================== EXPRESSÕES (retornam thunks) ==================

def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression'''
    left, right, op = p[1], p[3], p[2]
    if op == '+': p[0] = thunk(lambda: left() + right())
    elif op == '-': p[0] = thunk(lambda: left() - right())
    elif op == '*': p[0] = thunk(lambda: left() * right())
    elif op == '/': p[0] = thunk(lambda: left() / right())

def p_expression_num(p):
    '''expression : NUM'''
    val = p[1]
    p[0] = thunk(lambda v=val: v)

def p_expression_string(p):
    '''expression : STRING'''
    s = p[1][1:-1]
    p[0] = thunk(lambda v=s: v)

def p_expression_id(p):
    '''expression : ID'''
    name = p[1]
    def _get():
        if name not in declared:
            print(f"Erro: variável {name} não declarada.")
            return 0
        return symbol_table.get(name, 0)
    p[0] = thunk(_get)

def p_expression_group(p):
    '''expression : LPAREN expression RPAREN'''
    p[0] = p[2]

# ================== BOOLEANOS (retornam thunks) ==================

def p_boolexpr_rel(p):
    '''boolexpr : expression LT expression
                | expression GT expression
                | expression LE expression
                | expression GE expression
                | expression EQ expression
                | expression NE expression'''
    a_th, b_th, tok = p[1], p[3], p.slice[2].type
    def _cond():
        a, b = a_th(), b_th()
        if tok == 'LT': return a < b
        if tok == 'GT': return a > b
        if tok == 'LE': return a <= b
        if tok == 'GE': return a >= b
        if tok == 'EQ': return a == b
        if tok == 'NE': return a != b
    p[0] = thunk(_cond)

def p_boolexpr_true(p):
    '''boolexpr : TRUE'''
    p[0] = thunk(lambda: True)

def p_boolexpr_false(p):
    '''boolexpr : FALSE'''
    p[0] = thunk(lambda: False)

# ================== ERROS ==================
def p_error(p):
    if p:
        print(f"Erro de sintaxe no token {p.type} ({p.value})")
    else:
        print("Erro de sintaxe no final da entrada")

parser = yacc.yacc()
