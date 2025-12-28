# semantica_tac_4cols.py
import csv, re

# Reglas LR(1) (izq, longitud)
REGLAS = {
    1: ('E', 3), 2: ('E', 1), 3: ('R', 3), 4: ('R', 1),
    5: ('A', 3), 6: ('A', 3), 7: ('A', 1), 8: ('T', 3),
    9: ('T', 3), 10: ('T', 3), 11: ('T', 3), 12: ('T', 1),
    13: ('M', 3), 14: ('M', 3), 15: ('M', 1), 16: ('S', 3),
    17: ('S', 3), 18: ('S', 3), 19: ('S', 1), 20: ('F', 3),
    21: ('F', 2), 22: ('F', 2), 23: ('F', 1), 24: ('F', 1),
    25: ('F', 1), 26: ('F', 1), 27: ('F', 1), 28: ('F', 1),
}

# Léxico: ajustado al documento oficial
TOKEN_PATTERNS = [
    # deci: soporta 100., .5, 3.14 y enteros con punto en doc 6.2.2
    ('TK_DECI', r'(?:(?:\d+\.\d+)|(?:\d+\.)|(?:\.\d+))'),
    ('TK_NUM', r'\d+'),
    ('TK_TEXT', r'"(?:[^"\\]|\\.)*"'),
    ('TK_TRUE', r'true'),
    ('TK_FALSE', r'false'),
    ('TK_OR', r'\|\|'),
    ('TK_AND', r'&&'),
    ('TK_EQ', r'=='),
    ('TK_NEQ', r'!='),
    ('TK_LTE', r'<='),
    ('TK_GTE', r'>='),
    ('TK_LT', r'<'),
    ('TK_GT', r'>'),
    ('TK_PLUS', r'\+'),
    ('TK_MINUS', r'-'),
    ('TK_MULT', r'\*'),
    ('TK_DIV', r'/'),
    ('TK_MOD', r'%'),
    ('TK_NOT', r'!'),
    ('TK_LPAREN', r'\('),
    ('TK_RPAREN', r'\)'),
    # Identificador: sin guión bajo, inicia con letra, doc 6.2.1
    ('TK_ID', r'[a-zA-Z][a-zA-Z0-9]*'),
    ('SKIP', r'[ \t\n]+'),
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
    with open(fname,encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        reader.fieldnames=[h.strip() for h in reader.fieldnames]
        for row in reader:
            head=list(row.values())[0].lower().replace('estado','').replace('i','').strip()
            if not head.isdigit(): continue
            est=int(head); tabla[est]={}
            for k,v in row.items():
                if k!=list(row.keys())[0] and v.strip():
                    val=v.strip()
                    if (val[0] in 'Ii') and val[1:].isdigit(): val=val[1:]
                    tabla[est][k.strip()]=val
    return tabla

def obtener_tipo_token(t):
    return {'num':'int','deci':'float','true':'bool','false':'bool',
            'text':'string','id':'id','(':'(',')':')'}.get(t)

def verificar_tipos_regla(n,tipos):
    ops=[t for t in tipos if t not in [None,'(',')']]
    if n==23: return 'id'
    if n==24: return 'int'
    if n==25: return 'float'
    if n==26: return 'string'
    if n in [27,28]: return 'bool'
    if n in [2,4,7,12,15,19,20]: return ops[0] if ops else None
    if n in [13,14,16,17,18]:
        t1,t2=ops[0],ops[1]
        if t1 not in ['int','float','id'] or t2 not in ['int','float','id']:
            raise Exception(f"Error Semántico: aritmética inválida {t1},{t2}")
        return 'float' if 'float' in [t1,t2] else 'int'
    if n in [5,6,8,9,10,11]: return 'bool'
    if n in [1,3]: return 'bool'
    if n==21: return 'bool'
    if n==22:
        if ops and ops[0] not in ['int','float','id']:
            raise Exception("Error Semántico: '-' requiere número")
        return ops[0]
    return "unk"

def abreviar_tipo(t): return {'int':'I','float':'F','bool':'B','string':'S','id':'X'}.get(t,'-')

class TempGen:
    def __init__(self): self.n=0
    def new(self): self.n+=1; return f"t{self.n}"

def parse_semantico(expr,tabla,nombre_archivo):
    tokens=lexer(expr); pila=[('$',0,None,None)]; i=0
    temps=TempGen(); tac=[]; salida=[]
    # Ancho columnas (4 columnas, sin 'PILA TEMP')
    W_PILA,W_SEM,W_ENT=30,16,60
    header=f"{'PILA':<{W_PILA}} | {'PILA SEM':<{W_SEM}} | {'ENTRADA':<{W_ENT}} | ACCIÓN"
    sep="-"*len(header)
    salida.append(sep); salida.append(header); salida.append(sep)

    def safe(v): return v if v is not None and v!='' else '-'

    while True:
        est=pila[-1][1]
        tok=tokens[i]
        col=tok.type
        if col not in tabla.get(est,{}):
            salida.append(f"❌ ERROR: Token inesperado {tok.value}")
            break

        acc=tabla[est][col]
        pila_str=" ".join(str(x[1]) for x in pila)
        sem_str=" ".join(abreviar_tipo(x[2]) for x in pila)
        ent_str=" ".join(t.value for t in tokens[i:])
        salida.append(f"{pila_str:<{W_PILA}} | {sem_str:<{W_SEM}} | {ent_str:<{W_ENT}} | {acc}")

        if acc.startswith(('d','s')):
            nuevo=int(acc[1:])
            tipo=obtener_tipo_token(tok.type)
            place = tok.value if tok.type in ['id','num','deci','text','true','false'] else None
            pila.append((tok.type,nuevo,tipo,place)); i+=1

        elif acc.startswith('r'):
            n=int(acc[1:]); izq,num=REGLAS[n]
            hijos,tipos,places=[],[],[]
            for _ in range(num):
                s,estado,t,p=pila.pop()
                hijos.append(s); tipos.append(t); places.append(p)
            hijos.reverse(); tipos.reverse(); places.reverse()

            nuevo_tipo=verificar_tipos_regla(n,tipos)
            op_map={1:'||',3:'&&',5:'==',6:'!=',8:'<',9:'>',10:'<=',11:'>=',
                    13:'+',14:'-',16:'*',17:'/',18:'%',21:'!',22:'uminus'}

            if n in op_map:
                op=op_map[n]
                if n in [21,22]:  # unarias: F → ! F | - F
                    arg=places[-1]; res=temps.new()
                    tac.append((op,safe(arg),'-',res)); nuevo_place=res
                else:
                    args=[p for p in places if p is not None]
                    a1=args[0] if len(args)>0 else '-'
                    a2=args[1] if len(args)>1 else '-'
                    res=temps.new()
                    tac.append((op,safe(a1),safe(a2),res))
                    nuevo_place=res
            elif n==20:  # F → ( E )
                nuevo_place=places[1]
            elif n in [2,4,7,12,15,19]:
                nuevo_place=places[0]
            elif n in [23,24,25,26,27,28]:
                nuevo_place=places[0]
            else:
                nuevo_place=None

            topo=pila[-1][1]
            if izq not in tabla.get(topo,{}):
                salida.append("❌ ERROR: GOTO inválido")
                break
            goto=int(tabla[topo][izq])
            pila.append((izq,goto,nuevo_tipo,nuevo_place))

        elif acc=='acc':
            salida.append(sep)
            salida.append("✅ CADENA VÁLIDA (SINTAXIS Y TIPOS CORRECTOS)")
            if tac:
                salida.append("")
                salida.append("TAC (cuádruplos):")
                salida.append(f"{'op':<8} {'arg1':<12} {'arg2':<12} {'res':<8}")
                for op,a1,a2,r in tac:
                    salida.append(f"{op:<8} {safe(a1):<12} {safe(a2):<12} {safe(r):<8}")
            else:
                salida.append("(No se generó TAC)")
            break
        else:
            salida.append(f"❌ ERROR: Acción desconocida {acc}")
            break

    with open(nombre_archivo,'w',encoding='utf-8') as f:
        f.write("\n".join(salida))
    print(f"📄 Guardado: {nombre_archivo}")

# --- Main de pruebas y guardado ---
if __name__ == "__main__":
    tabla = cargar_tabla_csv('tabla_lr_krispy_final.csv')
    ejercicios = [
        "( id + id * id > id - id ) && ( id / id < id % id ) || ( id != id ) $",
        "( ( num + num ) * num - num / num >= num ) && ( id < id ) || ( id == id ) && ( id != id ) $",
        "( id * id + id % id <= id - id ) && ( true && false ) || ( id > id ) && ( id >= id ) $",
        "! ( ( id + id * id / id - id < num ) && ( id != id || id == id ) && ( true || false ) ) $",
        "( ( id + id * id > id - id ) && ( id / id < id % id ) || ( id != id ) $",           # inválida
        "( id + id * id id / id >= id ) && ( id < id || id != id ) && ( true && false ) $",   # inválida
        "( ( id + id * id - id / id > num ) && ( id == id ) || ( id <= id ) && ) $",          # inválida
    ]
    for idx, expr in enumerate(ejercicios, 1):
        try:
            parse_semantico(expr, tabla, f"ejercicio_{idx}_4cols.txt")
        except Exception as e:
            print(f"❌ ERROR en ejercicio {idx}: {e}")