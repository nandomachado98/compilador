from lexer import lexer
from sintatico import parser

print("=== Mini Compilador ===")
print("Digite um programa. Use '.' para finalizar cada comando.")
print("Exemplo:")
print('a := 3.5.')
print('b := 2.')
print('c := a * b + (a - b).')
print('escreva(c).')

while True:
    try:
        line = input(">> ")
    except EOFError:
        break
    if not line:
        continue
    parser.parse(line, lexer=lexer)   # 🔹 interpreta e executa na hora
