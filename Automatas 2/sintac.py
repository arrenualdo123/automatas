import csv
import re

# --- 1. REGLAS GRAMATICALES (Sintaxis) ---
REGLAS = {
    1: ('E', 3), 2: ('E', 1), 3: ('R', 3), 4: ('R', 1),
    5: ('A', 3), 6: ('A', 3), 7: ('A', 1), 8: ('T', 3),
    9: ('T', 3), 10: ('T', 3), 11: ('T', 3), 12: ('T', 1),
    13: ('M', 3), 14: ('M', 3), 15: ('M', 1), 16: ('S', 3),
    17: ('S', 3), 18: ('S', 3), 19: ('S', 1), 20: ('F', 3),
    21: ('F', 2), 22: ('F', 2), 23: ('F', 1), 24: ('F', 1),
    25: ('F', 1), 26: ('F', 1), 27: ('F', 1), 28: ('F', 1),
}

# --- 2. CONFIGURACIÓN DEL LEXER ---
TOKEN_PATTERNS = [
    ('TK_DECI', r'\d+\.\d+'), ('TK_NUM', r'\d+'), ('TK_TEXT', r'\"[^\"]*\"'),
    ('TK_TRUE', r'true'), ('TK_FALSE', r'false'), ('TK_OR', r'\|\|'),
    ('TK_AND', r'&&'), ('TK_EQ', r'=='), ('TK_NEQ', r'!='),
    ('TK_LTE', r'<='), ('TK_GTE', r'>='), ('TK_LT', r'<'),
    ('TK_GT', r'>'), ('TK_PLUS', r'\+'), ('TK_MINUS', r'-'),
    ('TK_MULT', r'\*'), ('TK_DIV', r'/'), ('TK_MOD', r'%'),
    ('TK_NOT', r'!'), ('TK_LPAREN', r'\('), ('TK_RPAREN', r'\)'),
    ('TK_ID', r'[a-zA-Z_]\w*'), ('SKIP', r'[ \t\n]+'),
]

TOKEN_MAP = {
    'TK_DECI': 'deci', 'TK_NUM': 'num', 'TK_TEXT': 'text',
    'TK_TRUE': 'true', 'TK_FALSE': 'false', 'TK_OR': '||',
    'TK_AND': '&&', 'TK_EQ': '==', 'TK_NEQ': '!=', 'TK_LTE': '<=',
    'TK_GTE': '>=', 'TK_LT': '<', 'TK_GT': '>', 'TK_PLUS': '+',
    'TK_MINUS': '-', 'TK_MULT': '*', 'TK_DIV': '/', 'TK_MOD': '%',
    'TK_NOT': '!', 'TK_LPAREN': '(', 'TK_RPAREN': ')', 'TK_ID': 'id',
}

class Token:
    def __init__(self, type, value):
        self.type = type
        self.value = value
    def __repr__(self): return self.value

def lexer(input_string):
    tokens = []
    regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_PATTERNS)
    for mo in re.finditer(regex, input_string):
        kind = mo.lastgroup
        if kind == 'SKIP': continue
        real_type = TOKEN_MAP.get(kind, kind)
        tokens.append(Token(real_type, mo.group()))
    tokens.append(Token('$', '$'))
    return tokens

def cargar_tabla_csv(nombre_archivo):
    tabla = {}
    try:
        with open(nombre_archivo, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            reader.fieldnames = [field.strip() for field in reader.fieldnames]
            for row in reader:
                val_estado = list(row.values())[0].lower().replace('i', '').replace('estado', '').strip()
                if not val_estado.isdigit(): continue
                estado = int(val_estado)
                tabla[estado] = {}
                for k, v in row.items():
                    if k != list(row.keys())[0] and v.strip():
                        val = v.strip()
                        if (val.startswith('I') or val.startswith('i')) and val[1:].isdigit(): val = val[1:]
                        tabla[estado][k] = val
        return tabla
    except FileNotFoundError:
        print(f"❌ ERROR: No se encuentra el archivo {nombre_archivo}"); exit()

# --- 3. MOTOR SINTÁCTICO (simplificado sin pila semántica) ---
def parse_semantico(entrada, tabla):
    tokens = lexer(entrada)
    pila = [('$', 0, None)] 
    indice = 0
    
    print(f"\nANÁLISIS DE: {entrada}")
    W_PILA, W_ENT, W_ACC = 40, 30, 15
    
    header = f"{'PILA':<{W_PILA}} | {'ENTRADA':<{W_ENT}} | {'ACCIÓN'}"
    print("-" * len(header))
    print(header)
    print("-" * len(header))

    while True:
        estado_actual = pila[-1][1]
        token_actual = tokens[indice]
        columna = token_actual.type
        
        if columna not in tabla[estado_actual]:
            raise Exception(f"Error Sintáctico: Token inesperado '{token_actual.value}'")
            
        accion = tabla[estado_actual][columna]
        
        pila_str = " ".join([str(x[1]) for x in pila])
        entrada_str = " ".join([t.value for t in tokens[indice:]])
        
        if len(pila_str) > W_PILA - 2: pila_str = "..." + pila_str[-(W_PILA-5):]
        if len(entrada_str) > W_ENT - 2: entrada_str = entrada_str[:W_ENT-5] + "..."
        
        print(f"{pila_str:<{W_PILA}} | {entrada_str:<{W_ENT}} | {accion}")
        
        if accion.startswith('d') or accion.startswith('s'): # SHIFT
            nuevo_estado = int(accion[1:])
            pila.append((token_actual.type, nuevo_estado, None))
            indice += 1
            
        elif accion.startswith('r'): # REDUCE
            num_regla = int(accion[1:])
            lado_izq, num_elementos = REGLAS[num_regla]
            for _ in range(num_elementos):
                pila.pop()
            estado_tope = pila[-1][1]
            if lado_izq not in tabla[estado_tope]: raise Exception("Error GOTO")
            goto_estado = int(tabla[estado_tope][lado_izq])
            pila.append((lado_izq, goto_estado, None))
            
        elif accion == 'acc':
            print("-" * len(header))
            print("✅ CADENA VÁLIDA (SINTAXIS CORRECTA)")
            return True
        else:
            raise Exception(f"Acción desconocida: {accion}")

# --- 4. EJECUCIÓN ---
if __name__ == "__main__":
    archivo_tabla = 'tabla_lr_krispy_final.csv'
    try:
        tabla_memoria = cargar_tabla_csv(archivo_tabla)
        print("✅ Tabla cargada. Sistema listo.")
    except SystemExit:
        exit()

    print("\n--- MODO INTERACTIVO DE PRUEBAS ---")
    print("Escribe una expresión y presiona Enter.")
    print("Escribe 'salir' para terminar.\n")

    while True:
        try:
            entrada = input(">> ")
            if entrada.lower() in ['salir', 'exit']:
                break
            if not entrada.strip():
                continue
            
            parse_semantico(entrada, tabla_memoria)
            
        except Exception as e:
            print(f"❌ ERROR: {e}")