from lexer import lexer
from sintatico import parser

print("=== Mini Compilador ===")
print("Digite um programa. Use '.' para finalizar cada comando.")
print("Exemplos:")
print('declare a.')
print('a := 0.')
print('for (a:=0; a<3; a:=a+1) escreva(a).')
print('do escreva(a). while (a<3).')

while True:
    try:
        line = input(">> ")
    except EOFError:
        break
    if not line:
        continue
    cmd = parser.parse(line, lexer=lexer)  # retorna thunk
    if callable(cmd):
        cmd()
