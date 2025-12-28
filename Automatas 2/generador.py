import csv
import re
import random

"""
================================================================================
  COMPILADOR FINAL: Parser LR -> TAC -> MASM 8086
  ------------------------------------------------------------------------------
  1. Carga Tabla LR.
  2. Analiza Sintaxis y Semántica (Tipado Estricto Java).
  3. Genera Código Intermedio (TAC).
  4. Genera Assembly compatible con MASM/DOSBox.
================================================================================
"""

# ==============================================================================
#  1. GRAMÁTICA Y LEXER
# ==============================================================================
REGLAS = {
    1: ('E', 3), 2: ('E', 1), 3: ('R', 3), 4: ('R', 1),
    5: ('A', 3), 6: ('A', 3), 7: ('A', 1), 8: ('T', 3),
    9: ('T', 3), 10: ('T', 3), 11: ('T', 3), 12: ('T', 1),
    13: ('M', 3), 14: ('M', 3), 15: ('M', 1), 16: ('S', 3),
    17: ('S', 3), 18: ('S', 3), 19: ('S', 1), 20: ('F', 3),
    21: ('F', 2), 22: ('F', 2), 23: ('F', 1), 24: ('F', 1),
    25: ('F', 1), 26: ('F', 1), 27: ('F', 1), 28: ('F', 1),
}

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
    'TK_DECI':'deci','TK_NUM':'num','TK_TEXT':'text',
    'TK_TRUE':'true','TK_FALSE':'false','TK_OR':'||','TK_AND':'&&',
    'TK_EQ':'==','TK_NEQ':'!=','TK_LTE':'<=','TK_GTE':'>=','TK_LT':'<','TK_GT':'>',
    'TK_PLUS':'+','TK_MINUS':'-','TK_MULT':'*','TK_DIV':'/','TK_MOD':'%',
    'TK_NOT':'!','TK_LPAREN':'(','TK_RPAREN':')','TK_ID':'id',
}

class Token:
    def __init__(self,t,v): self.type=t; self.value=v
    def __repr__(self): return self.value

def lexer(s):
    regex='|'.join(f'(?P<{n}>{p})' for n,p in TOKEN_PATTERNS)
    tokens=[]
    for mo in re.finditer(regex,s):
        k=mo.lastgroup
        if k=='SKIP': continue
        tokens.append(Token(TOKEN_MAP.get(k,k),mo.group()))
    tokens.append(Token('$','$'))
    return tokens

def cargar_tabla_csv(fname):
    tabla={}
    try:
        with open(fname,encoding='utf-8-sig') as f:
            reader=csv.DictReader(f)
            reader.fieldnames=[h.strip() for h in reader.fieldnames]
            col_estado = reader.fieldnames[0]
            for row in reader:
                val_raw = row[col_estado]
                val_clean = val_raw.lower().replace('estado','').replace('i','').strip()
                if not val_clean.isdigit(): continue
                est=int(val_clean)
                tabla[est]={}
                for k,v in row.items():
                    if k!=col_estado and v and v.strip():
                        acc=v.strip()
                        if (acc[0] in 'Ii') and acc[1:].isdigit(): acc=acc[1:]
                        tabla[est][k]=acc
        print(f"✅ Tabla cargada: {len(tabla)} estados.")
        return tabla
    except Exception as e:
        print(f"❌ ERROR CARGANDO TABLA: {e}"); exit()

# ==============================================================================
#  2. SEMÁNTICA (POLICÍA DE TIPOS ESTRICTA)
# ==============================================================================
def verificar_tipos_regla(n,tipos):
    ops=[t for t in tipos if t not in [None,'(',')']]
    
    # 1. Base
    if n==23: return 'id'
    if n==24: return 'int'
    if n==25: return 'float'
    if n==26: return 'string'
    if n in [27,28]: return 'bool'
    
    # 2. Propagación
    if n in [2,4,7,12,15,19,20]: return ops[0]

    # 3. Aritmética (Solo números)
    if n in [13,14,16,17,18]:
        t1,t2 = ops[0],ops[1]
        if t1 not in ['int','float','id'] or t2 not in ['int','float','id']:
            raise Exception(f"Error Semántico (Java): Aritmética inválida entre '{t1}' y '{t2}'")
        return 'float' if 'float' in [t1,t2] else 'int'

    # 4. Relacional (Compatibles -> Bool)
    if n in [5,6,8,9,10,11]:
        return 'bool'

    # 5. Lógica (Solo Bool -> Bool)
    if n in [1,3]: 
        t1,t2 = ops[0],ops[1]
        if t1 not in ['bool','id'] or t2 not in ['bool','id']:
             raise Exception(f"Error Semántico (Java): Lógica requiere 'bool', se encontró '{t1}' y '{t2}'")
        return 'bool'
        
    # 6. Unarios
    if n==21: # !
        if ops[0] not in ['bool','id']: raise Exception("Error Semántico: '!' requiere bool")
        return 'bool'
    if n==22: # -
        if ops[0] not in ['int','float','id']: raise Exception("Error Semántico: '-' requiere número")
        return ops[0]

    return "unk"

# ==============================================================================
#  3. GENERADOR DE TAC (Código de Tres Direcciones)
# ==============================================================================
class TempGen:
    def __init__(self): self.n=0
    def new(self): self.n+=1; return f"t{self.n}"
    def count(self): return self.n

def generar_tac(expr, tabla):
    tokens=lexer(expr); pila=[('$',0,None,None)]; i=0
    temps=TempGen(); tac=[]
    variables_usadas = set()

    def obtener_tipo_token_tac(tt):
        if tt in ['num','deci']: return 'int'
        if tt in ['true','false']: return 'bool'
        if tt == 'id': return 'id'
        if tt == 'text': return 'string'
        return None

    while True:
        est=pila[-1][1]; tok=tokens[i]; col=tok.type
        if col not in tabla[est]: raise Exception(f"Token inesperado {tok.value}")

        acc=tabla[est][col]
        
        if acc.startswith(('d','s')):
            nuevo=int(acc[1:])
            if tok.type=='id': variables_usadas.add(tok.value)
            place = tok.value if tok.type in ['id','num','true','false'] else None
            
            if place=='true': place='1'
            if place=='false': place='0'
            
            # Guardamos TIPO para la validación semántica
            tipo_sem = obtener_tipo_token_tac(tok.type)
            pila.append((tok.type,nuevo,tipo_sem,place)); i+=1

        elif acc.startswith('r'):
            n=int(acc[1:]); izq,num=REGLAS[n]
            places=[]; tipos_hijos=[]
            
            for _ in range(num):
                _, _, t, p = pila.pop()
                places.append(p); tipos_hijos.append(t)
            places.reverse(); tipos_hijos.reverse()

            # --- VALIDACIÓN SEMÁNTICA ---
            nuevo_tipo = verificar_tipos_regla(n, tipos_hijos)

            # Generación de TAC
            op_map={1:'||',3:'&&',5:'==',6:'!=',8:'<',9:'>',10:'<=',11:'>=',
                    13:'+',14:'-',16:'*',17:'/',18:'%',21:'!',22:'uminus'}

            nuevo_place = None
            if n in op_map:
                op=op_map[n]
                res=temps.new()
                if n in [21,22]: # Unario
                    arg=places[-1]
                    tac.append((op, arg, None, res))
                else: # Binario
                    args=[p for p in places if p is not None]
                    a1=args[0] if len(args)>0 else '0'
                    a2=args[1] if len(args)>1 else '0'
                    tac.append((op, a1, a2, res))
                nuevo_place=res
            
            elif n==20: nuevo_place=places[1]
            elif n in [2,4,7,12,15,19]: nuevo_place=places[0]
            elif n in [23,24,25,26,27,28]: nuevo_place=places[0]

            topo=pila[-1][1]
            goto=int(tabla[topo][izq])
            pila.append((izq,goto,nuevo_tipo,nuevo_place))

        elif acc=='acc':
            return tac, variables_usadas, temps.count()

# ==============================================================================
#  4. GENERADOR MASM
# ==============================================================================
def generar_asm_desde_tac(tac, variables, num_temps, num_ejercicio, expresion_orig):
    asm = []
    asm.append(f"; EJERCICIO {num_ejercicio}")
    asm.append(f"; EXPR: {expresion_orig}")
    asm.append(".model small")
    asm.append(".stack 100h")
    asm.append(".data")
    
    asm.append("  ; Variables")
    for var in sorted(list(variables)):
        val = random.randint(1, 10) 
        asm.append(f"  {var} DW {val}")
    for i in range(1, num_temps + 1):
        asm.append(f"  t{i} DW 0")
        
    asm.append("  msg_res DB 0Dh, 0Ah, 'Resultado Final (AX): $'")
    asm.append("")
    
    asm.append(".code")
    asm.append("main PROC")
    asm.append("  mov ax, @data")
    asm.append("  mov ds, ax")
    asm.append("")
    
    label_counter = 0
    def cargar_ax(op):
        if str(op).replace('-','').isdigit(): return f"  mov ax, {op}"
        return f"  mov ax, {op}"

    for op, arg1, arg2, res in tac:
        asm.append(f"  ; {res} = {arg1} {op} {arg2 if arg2 else ''}")
        
        if op == '+':
            asm.append(cargar_ax(arg1))
            asm.append(f"  add ax, {arg2}")
            asm.append(f"  mov {res}, ax")
        elif op == '-':
            asm.append(cargar_ax(arg1))
            asm.append(f"  sub ax, {arg2}")
            asm.append(f"  mov {res}, ax")
        elif op == '*':
            asm.append(cargar_ax(arg1))
            asm.append(f"  mov bx, {arg2}")
            asm.append("  imul bx")
            asm.append(f"  mov {res}, ax")
        elif op in ['/','%']:
            asm.append(cargar_ax(arg1))
            asm.append("  cwd")
            asm.append(f"  mov bx, {arg2}")
            asm.append("  idiv bx")
            if op == '%': asm.append(f"  mov {res}, dx")
            else: asm.append(f"  mov {res}, ax")
        elif op == '&&':
            asm.append(cargar_ax(arg1))
            asm.append(f"  mov bx, {arg2}")
            asm.append("  and ax, bx")
            asm.append(f"  mov {res}, ax")
        elif op == '||':
            asm.append(cargar_ax(arg1))
            asm.append(f"  mov bx, {arg2}")
            asm.append("  or ax, bx")
            asm.append(f"  mov {res}, ax")
        elif op == '!':
            asm.append(cargar_ax(arg1))
            asm.append("  xor ax, 1")
            asm.append("  and ax, 1")
            asm.append(f"  mov {res}, ax")
        elif op in ['<','>','<=','>=','==','!=']:
            lbl_true = f"L_TRUE_{label_counter}"
            lbl_end = f"L_END_{label_counter}"
            label_counter += 1
            asm.append(cargar_ax(arg1))
            asm.append(f"  cmp ax, {arg2}")
            jmp_map = {'==':'je', '!=':'jne', '>':'jg', '<':'jl', '>=':'jge', '<=':'jle'}
            asm.append(f"  {jmp_map[op]} {lbl_true}")
            asm.append("  mov ax, 0")
            asm.append(f"  jmp {lbl_end}")
            asm.append(f"{lbl_true}:")
            asm.append("  mov ax, 1")
            asm.append(f"{lbl_end}:")
            asm.append(f"  mov {res}, ax")
        asm.append("")

    last_res = tac[-1][3] if tac else 'ax'
    asm.append("  ; --- FIN ---")
    asm.append(f"  mov ax, {last_res}")
    asm.append("  call PRINT_AX")
    asm.append("  mov ax, 4c00h")
    asm.append("  int 21h")
    asm.append("main ENDP")
    
    asm.append(getRutaPrintAX())
    asm.append("END main")
    return "\n".join(asm)

def getRutaPrintAX():
    return """
PRINT_AX PROC
  push ax
  push bx
  push cx
  push dx
  push si
  push ax
  lea dx, msg_res
  mov ah, 09h
  int 21h
  pop ax
  mov bx, ax
  or bx, bx
  jns es_positivo
  push ax
  mov dl, '-'
  mov ah, 02h
  int 21h
  pop ax
  neg ax
es_positivo:
  mov bx, 10
  xor cx, cx
ciclo_div:
  xor dx, dx
  div bx
  push dx
  inc cx
  or ax, ax
  jnz ciclo_div
ciclo_print:
  pop dx
  add dl, 30h
  mov ah, 02h
  int 21h
  loop ciclo_print
  pop si
  pop dx
  pop cx
  pop bx
  pop ax
  ret
PRINT_AX ENDP
"""

# ==============================================================================
#  5. EJECUCIÓN
# ==============================================================================
if __name__ == "__main__":
    tabla = cargar_tabla_csv('tabla_lr_krispy_final.csv')
    ejercicios = [
        "( id + id * id > id - id ) && ( id / id < id % id ) || ( id != id ) $",
        "( ( num + num ) * num - num / num >= num ) && ( id < id ) || ( id == id ) && ( id != id ) $",
        "( id * id + id % id <= id - id ) && ( true && false ) || ( id > id ) && ( id >= id ) $",
        "! ( ( id + id * id / id - id < num ) && ( id != id || id == id ) && ( true || false ) ) $",
        "( ( id + id * id > id - id ) && ( id / id < id % id ) || ( id != id ) $",           # inválida
        "( id + id * id id / id >= id ) && ( id < id || id != id ) && ( true && false ) $",   # inválida
        "( ( id + id * id - id / id > num ) && ( id == id ) || ( id <= id ) && ) $"
    ]

    print(f"\n{'='*60}\n GENERADOR MASM TAC \n{'='*60}")
    for idx, expr in enumerate(ejercicios, 1):
        try:
            tac_list, vars, n_temps = generar_tac(expr, tabla)
            asm = generar_asm_desde_tac(tac_list, vars, n_temps, idx, expr)
            with open(f"ejercicio_{idx}.asm", "w") as f: f.write(asm)
            print(f"✅ Ejercicio {idx}: Generado CORRECTAMENTE")
        except Exception as e:
            print(f"❌ Ejercicio {idx}: OMITIDO ({e})")
