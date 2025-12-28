"""
================================================================================
ANALIZADOR LÉXICO - LENGUAJE KRISPY
================================================================================

Institución: Instituto Tecnológico Superior De Jalisco - La Huerta
Materia: Lenguajes y Autómatas I - Tema IV: Analizador Léxico
Autores: Agustín Medina Bautista, Jese Salomon Arreola Torres, 
         Marco Antonio Flores Pelayo
Fecha: 2025

================================================================================
DESCRIPCIÓN
================================================================================

El analizador léxico (lexer) es la primera fase del compilador de Krispy.
Su función principal es:

1. Leer caracteres de entrada del código fuente
2. Agruparlos en componentes léxicos (tokens)
3. Eliminar comentarios y espacios en blanco
4. Relacionar errores con línea y columna del programa fuente

Este analizador reconoce:
- Declaración de variables (num, deci, text, logic)
- Identificadores
- Estructuras de control (check-otherwise, loopWhile, repeat-until, iterate)
- Función principal (main)
- Funciones de entrada/salida (sys.read*, sys.print, sys.println)
- Asignación de datos
- Operadores (aritméticos, lógicos, relacionales)
- Literales (números, texto, booleanos)

================================================================================
"""

import re
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Tuple

class TokenType(Enum):
    """Tipos de tokens del lenguaje Krispy"""
    
    # ========== PALABRAS CLAVE - TIPOS DE DATOS ==========
    KEYWORD_NUM = "KEYWORD_NUM"
    KEYWORD_DECI = "KEYWORD_DECI"
    KEYWORD_TEXT = "KEYWORD_TEXT"
    KEYWORD_LOGIC = "KEYWORD_LOGIC"
    
    # ========== PALABRAS CLAVE - ESTRUCTURAS DE CONTROL ==========
    KEYWORD_CHECK = "KEYWORD_CHECK"           # Si
    KEYWORD_OTHERWISE = "KEYWORD_OTHERWISE"   # Else
    KEYWORD_LOOPWHILE = "KEYWORD_LOOPWHILE"   # While
    KEYWORD_REPEAT = "KEYWORD_REPEAT"         # Do
    KEYWORD_UNTIL = "KEYWORD_UNTIL"           # While (parte del do-while)
    KEYWORD_ITERATE = "KEYWORD_ITERATE"       # For
    
    # ========== PALABRAS CLAVE - SELECCIÓN MÚLTIPLE ==========
    KEYWORD_SELECT = "KEYWORD_SELECT"
    KEYWORD_WHEN = "KEYWORD_WHEN"
    KEYWORD_DEFAULT = "KEYWORD_DEFAULT"
    
    # ========== PALABRAS CLAVE - CONTROL DE FLUJO ==========
    KEYWORD_BREAK = "KEYWORD_BREAK"
    KEYWORD_CONTINUE = "KEYWORD_CONTINUE"
    KEYWORD_MAIN = "KEYWORD_MAIN"             # Función principal
    
    # ========== LITERALES BOOLEANOS ==========
    LITERAL_TRUE = "LITERAL_TRUE"
    LITERAL_FALSE = "LITERAL_FALSE"
    
    # ========== IDENTIFICADORES Y LITERALES ==========
    IDENTIFIER = "IDENTIFIER"
    LITERAL_NUM = "LITERAL_NUM"               # Número entero
    LITERAL_DECI = "LITERAL_DECI"             # Número decimal
    LITERAL_TEXT = "LITERAL_TEXT"             # Cadena de texto
    
    # ========== OPERADORES ARITMÉTICOS ==========
    OPERATOR_PLUS = "OPERATOR_PLUS"           # +
    OPERATOR_MINUS = "OPERATOR_MINUS"         # -
    OPERATOR_MULT = "OPERATOR_MULT"           # *
    OPERATOR_DIV = "OPERATOR_DIV"             # /
    OPERATOR_MOD = "OPERATOR_MOD"             # %
    
    # ========== OPERADORES RELACIONALES ==========
    OPERATOR_LT = "OPERATOR_LT"               # <
    OPERATOR_GT = "OPERATOR_GT"               # >
    OPERATOR_LE = "OPERATOR_LE"               # <=
    OPERATOR_GE = "OPERATOR_GE"               # >=
    
    # ========== OPERADORES DE IGUALDAD ==========
    OPERATOR_EQ = "OPERATOR_EQ"               # ==
    OPERATOR_NE = "OPERATOR_NE"               # !=
    
    # ========== OPERADORES LÓGICOS ==========
    OPERATOR_AND = "OPERATOR_AND"             # &&
    OPERATOR_OR = "OPERATOR_OR"               # ||
    OPERATOR_NOT = "OPERATOR_NOT"             # !
    
    # ========== ASIGNACIÓN ==========
    OPERATOR_ASSIGN = "OPERATOR_ASSIGN"       # =
    
    # ========== DELIMITADORES ==========
    DELIM_LPAREN = "DELIM_LPAREN"             # (
    DELIM_RPAREN = "DELIM_RPAREN"             # )
    DELIM_LBRACE = "DELIM_LBRACE"             # {
    DELIM_RBRACE = "DELIM_RBRACE"             # }
    DELIM_SEMICOLON = "DELIM_SEMICOLON"       # ;
    DELIM_COMMA = "DELIM_COMMA"               # ,
    DELIM_COLON = "DELIM_COLON"               # :
    DELIM_DOT = "DELIM_DOT"                   # .
    
    # ========== FUNCIÓN SISTEMA ==========
    FUNCTION_SYS = "FUNCTION_SYS"             # sys
    
    # ========== FIN DE ARCHIVO ==========
    EOF = "EOF"
    
    # ========== ERROR ==========
    ERROR = "ERROR"


@dataclass
class Token:
    """
    Representa un token extraído del código fuente.
    
    Atributos:
        type: Tipo del token (TokenType)
        value: Valor/lexema del token
        line: Número de línea donde se encontró
        column: Número de columna donde se encontró
    """
    type: TokenType
    value: str
    line: int
    column: int
    
    def __repr__(self):
        return f"Token({self.type.name}, '{self.value}', {self.line}:{self.column})"
    
    def __str__(self):
        return f"[{self.type.name:30}] '{self.value:20}' Línea:{self.line:3} Col:{self.column:3}"


class AnalizadorLexico:
    """
    Analizador Léxico para el lenguaje Krispy.
    
    Realiza el análisis léxico (tokenización) de código Krispy:
    1. Elimina comentarios (// y /* */)
    2. Elimina espacios en blanco innecesarios
    3. Reconoce tokens (palabras clave, identificadores, operadores, etc.)
    4. Reporta errores con ubicación (línea:columna)
    5. Genera lista de tokens para el analizador sintáctico
    """
    
    # ========== PALABRAS CLAVE DEL LENGUAJE ==========
    PALABRAS_CLAVE = {
        # Tipos de datos
        'num': TokenType.KEYWORD_NUM,
        'deci': TokenType.KEYWORD_DECI,
        'text': TokenType.KEYWORD_TEXT,
        'logic': TokenType.KEYWORD_LOGIC,
        
        # Estructuras de control
        'check': TokenType.KEYWORD_CHECK,
        'otherwise': TokenType.KEYWORD_OTHERWISE,
        'loopWhile': TokenType.KEYWORD_LOOPWHILE,
        'repeat': TokenType.KEYWORD_REPEAT,
        'until': TokenType.KEYWORD_UNTIL,
        'iterate': TokenType.KEYWORD_ITERATE,
        
        # Selección múltiple
        'select': TokenType.KEYWORD_SELECT,
        'when': TokenType.KEYWORD_WHEN,
        'default': TokenType.KEYWORD_DEFAULT,
        
        # Control de flujo
        'break': TokenType.KEYWORD_BREAK,
        'continue': TokenType.KEYWORD_CONTINUE,
        'main': TokenType.KEYWORD_MAIN,
        
        # Booleanos
        'true': TokenType.LITERAL_TRUE,
        'false': TokenType.LITERAL_FALSE,
        
        # Sistema
        'sys': TokenType.FUNCTION_SYS,
    }
    
    def __init__(self, codigo_fuente: str):
        """
        Inicializa el analizador léxico.
        
        Args:
            codigo_fuente: Código Krispy a analizar
        """
        self.codigo_fuente = codigo_fuente
        self.posicion = 0
        self.linea = 1
        self.columna = 1
        self.tokens: List[Token] = []
        self.errores: List[str] = []
    
    # ========== MÉTODOS DE FUNCIONES SECUNDARIAS ==========
    
    def eliminar_comentarios(self) -> str:
        """
        Elimina comentarios de línea (//) y bloque (/* */) del código.
        
        Función secundaria: Eliminar comentarios del programa fuente
        
        Returns:
            Código sin comentarios
        """
        codigo = self.codigo_fuente
        
        # Eliminar comentarios de bloque /* */
        codigo = re.sub(r'/\*[\s\S]*?\*/', '', codigo)
        
        # Eliminar comentarios de línea //
        codigo = re.sub(r'//.*?(?=\n|$)', '', codigo)
        
        return codigo
    
    def limpiar_espacios_excesivos(self) -> None:
        """
        Limpia espacios en blanco innecesarios (espacios múltiples, TABs).
        
        Función secundaria: Eliminar espacios en blanco innecesarios
        """
        # Reemplazar múltiples espacios por uno
        self.codigo_fuente = re.sub(r' +', ' ', self.codigo_fuente)
        # Reemplazar TABs por espacios
        self.codigo_fuente = re.sub(r'\t', '    ', self.codigo_fuente)
    
    # ========== MÉTODOS AUXILIARES DE VALIDACIÓN ==========
    
    def es_digito(self, char: str) -> bool:
        """Valida si un carácter es dígito (0-9)"""
        return char and char.isdigit()
    
    def es_letra(self, char: str) -> bool:
        """Valida si un carácter es letra (a-z, A-Z)"""
        return char and char.isalpha()
    
    def es_espacio_blanco(self, char: str) -> bool:
        """Valida si un carácter es espacio en blanco (espacio, TAB, \n, \r)"""
        return char and char in ' \t\n\r'
    
    # ========== MÉTODOS DE NAVEGACIÓN ==========
    
    def obtener_caracter_actual(self) -> Optional[str]:
        """Obtiene el carácter actual sin avanzar la posición"""
        if self.posicion < len(self.codigo_fuente):
            return self.codigo_fuente[self.posicion]
        return None
    
    def obtener_siguiente_caracter(self) -> Optional[str]:
        """Obtiene el siguiente carácter sin avanzar (look-ahead)"""
        if self.posicion + 1 < len(self.codigo_fuente):
            return self.codigo_fuente[self.posicion + 1]
        return None
    
    def avanzar(self) -> None:
        """
        Avanza una posición en el código fuente.
        Actualiza línea y columna automáticamente.
        """
        if self.posicion < len(self.codigo_fuente):
            if self.codigo_fuente[self.posicion] == '\n':
                self.linea += 1
                self.columna = 1
            else:
                self.columna += 1
            self.posicion += 1
    
    def saltar_espacios_blanco(self) -> None:
        """
        Salta espacios en blanco sin generar tokens.
        
        Función secundaria: Ignorar espacios, TABs y saltos de línea
        """
        while self.obtener_caracter_actual() and self.es_espacio_blanco(self.obtener_caracter_actual()):
            self.avanzar()
    
    # ========== MÉTODOS DE LECTURA DE TOKENS ==========
    
    def leer_identificador(self) -> str:
        """
        Lee un identificador o palabra clave.
        
        Regla: [a-zA-Z][a-zA-Z0-9]*
        
        Returns:
            Cadena del identificador
        """
        inicio = self.posicion
        while self.obtener_caracter_actual() and (
            self.es_letra(self.obtener_caracter_actual()) or 
            self.es_digito(self.obtener_caracter_actual())
        ):
            self.avanzar()
        return self.codigo_fuente[inicio:self.posicion]
    
    def leer_numero(self) -> Tuple[str, TokenType]:
        """
        Lee un número (entero o decimal).
        
        Reglas: 
        - Número: [0-9]+
        - Decimal: [0-9]*\.[0-9]+ | [0-9]+\.
        
        Returns:
            Tupla (valor, tipo) donde tipo es LITERAL_NUM o LITERAL_DECI
        """
        inicio = self.posicion
        tiene_punto = False
        
        # Leer dígitos antes del punto
        while self.obtener_caracter_actual() and self.es_digito(self.obtener_caracter_actual()):
            self.avanzar()
        
        # Leer punto y decimales
        if self.obtener_caracter_actual() == '.':
            tiene_punto = True
            self.avanzar()
            while self.obtener_caracter_actual() and self.es_digito(self.obtener_caracter_actual()):
                self.avanzar()
        
        valor = self.codigo_fuente[inicio:self.posicion]
        tipo = TokenType.LITERAL_DECI if tiene_punto else TokenType.LITERAL_NUM
        return valor, tipo
    
    def leer_cadena(self) -> str:
        """
        Lee una cadena de texto entre comillas dobles.
        
        Soporta escapes: \n, \t, \", \\
        
        Returns:
            Valor de la cadena (sin comillas)
        """
        self.avanzar()  # Salta comilla de apertura
        inicio = self.posicion
        
        while self.obtener_caracter_actual() and self.obtener_caracter_actual() != '"':
            if self.obtener_caracter_actual() == '\\':
                self.avanzar()  # Salta carácter de escape
            self.avanzar()
        
        valor = self.codigo_fuente[inicio:self.posicion]
        
        if self.obtener_caracter_actual() == '"':
            self.avanzar()  # Salta comilla de cierre
        else:
            self.errores.append(f"Línea {self.linea}, Columna {self.columna}: Cadena sin cerrar")
        
        return valor
    
    # ========== MÉTODO PRINCIPAL: TOKENIZACIÓN ==========
    
    def tokenizar(self) -> List[Token]:
        """
        Realiza la tokenización completa del código fuente.
        
        Proceso:
        1. Elimina comentarios
        2. Procesa caracteres uno a uno
        3. Agrupa en tokens
        4. Reporta errores con ubicación
        
        Returns:
            Lista de tokens generados
        """
        # Función secundaria: Eliminar comentarios
        codigo_limpio = self.eliminar_comentarios()
        self.codigo_fuente = codigo_limpio
        self.posicion = 0
        self.linea = 1
        self.columna = 1
        
        while self.posicion < len(self.codigo_fuente):
            # Función secundaria: Saltar espacios en blanco
            self.saltar_espacios_blanco()
            
            if self.posicion >= len(self.codigo_fuente):
                break
            
            char = self.obtener_caracter_actual()
            linea_token = self.linea
            columna_token = self.columna
            
            # ========== IDENTIFICADORES Y PALABRAS CLAVE ==========
            if self.es_letra(char):
                identificador = self.leer_identificador()
                tipo = self.PALABRAS_CLAVE.get(identificador, TokenType.IDENTIFIER)
                self.tokens.append(Token(tipo, identificador, linea_token, columna_token))
            
            # ========== NÚMEROS ==========
            elif self.es_digito(char):
                valor, tipo = self.leer_numero()
                self.tokens.append(Token(tipo, valor, linea_token, columna_token))
            
            # ========== CADENAS DE TEXTO ==========
            elif char == '"':
                valor = self.leer_cadena()
                self.tokens.append(Token(TokenType.LITERAL_TEXT, valor, linea_token, columna_token))
            
            # ========== OPERADORES Y DELIMITADORES ==========
            elif char == '+':
                self.tokens.append(Token(TokenType.OPERATOR_PLUS, char, linea_token, columna_token))
                self.avanzar()
            elif char == '-':
                self.tokens.append(Token(TokenType.OPERATOR_MINUS, char, linea_token, columna_token))
                self.avanzar()
            elif char == '*':
                self.tokens.append(Token(TokenType.OPERATOR_MULT, char, linea_token, columna_token))
                self.avanzar()
            elif char == '/':
                self.tokens.append(Token(TokenType.OPERATOR_DIV, char, linea_token, columna_token))
                self.avanzar()
            elif char == '%':
                self.tokens.append(Token(TokenType.OPERATOR_MOD, char, linea_token, columna_token))
                self.avanzar()
            elif char == '=':
                if self.obtener_siguiente_caracter() == '=':
                    self.tokens.append(Token(TokenType.OPERATOR_EQ, '==', linea_token, columna_token))
                    self.avanzar()
                    self.avanzar()
                else:
                    self.tokens.append(Token(TokenType.OPERATOR_ASSIGN, char, linea_token, columna_token))
                    self.avanzar()
            elif char == '!':
                if self.obtener_siguiente_caracter() == '=':
                    self.tokens.append(Token(TokenType.OPERATOR_NE, '!=', linea_token, columna_token))
                    self.avanzar()
                    self.avanzar()
                else:
                    self.tokens.append(Token(TokenType.OPERATOR_NOT, char, linea_token, columna_token))
                    self.avanzar()
            elif char == '<':
                if self.obtener_siguiente_caracter() == '=':
                    self.tokens.append(Token(TokenType.OPERATOR_LE, '<=', linea_token, columna_token))
                    self.avanzar()
                    self.avanzar()
                else:
                    self.tokens.append(Token(TokenType.OPERATOR_LT, char, linea_token, columna_token))
                    self.avanzar()
            elif char == '>':
                if self.obtener_siguiente_caracter() == '=':
                    self.tokens.append(Token(TokenType.OPERATOR_GE, '>=', linea_token, columna_token))
                    self.avanzar()
                    self.avanzar()
                else:
                    self.tokens.append(Token(TokenType.OPERATOR_GT, char, linea_token, columna_token))
                    self.avanzar()
            elif char == '&':
                if self.obtener_siguiente_caracter() == '&':
                    self.tokens.append(Token(TokenType.OPERATOR_AND, '&&', linea_token, columna_token))
                    self.avanzar()
                    self.avanzar()
                else:
                    self.errores.append(f"Línea {linea_token}, Columna {columna_token}: Operador inválido '&'")
                    self.avanzar()
            elif char == '|':
                if self.obtener_siguiente_caracter() == '|':
                    self.tokens.append(Token(TokenType.OPERATOR_OR, '||', linea_token, columna_token))
                    self.avanzar()
                    self.avanzar()
                else:
                    self.errores.append(f"Línea {linea_token}, Columna {columna_token}: Operador inválido '|'")
                    self.avanzar()
            elif char == '(':
                self.tokens.append(Token(TokenType.DELIM_LPAREN, char, linea_token, columna_token))
                self.avanzar()
            elif char == ')':
                self.tokens.append(Token(TokenType.DELIM_RPAREN, char, linea_token, columna_token))
                self.avanzar()
            elif char == '{':
                self.tokens.append(Token(TokenType.DELIM_LBRACE, char, linea_token, columna_token))
                self.avanzar()
            elif char == '}':
                self.tokens.append(Token(TokenType.DELIM_RBRACE, char, linea_token, columna_token))
                self.avanzar()
            elif char == ';':
                self.tokens.append(Token(TokenType.DELIM_SEMICOLON, char, linea_token, columna_token))
                self.avanzar()
            elif char == ',':
                self.tokens.append(Token(TokenType.DELIM_COMMA, char, linea_token, columna_token))
                self.avanzar()
            elif char == ':':
                self.tokens.append(Token(TokenType.DELIM_COLON, char, linea_token, columna_token))
                self.avanzar()
            elif char == '.':
                self.tokens.append(Token(TokenType.DELIM_DOT, char, linea_token, columna_token))
                self.avanzar()
            else:
                # Carácter no reconocido
                self.errores.append(f"Línea {linea_token}, Columna {columna_token}: Carácter no reconocido '{char}'")
                self.avanzar()
        
        # Agregar token de fin de archivo
        self.tokens.append(Token(TokenType.EOF, '', self.linea, self.columna))
        return self.tokens
    
    # ========== MÉTODOS DE REPORTE ==========
    
    def obtener_errores(self) -> List[str]:
        """
        Función secundaria: Relacionar errores con programa fuente
        
        Returns:
            Lista de errores léxicos encontrados con ubicación
        """
        return self.errores
    
    def mostrar_tokens(self) -> None:
        """Imprime tabla formateada de tokens reconocidos"""
        print("\n" + "="*90)
        print("ANÁLISIS LÉXICO - TOKENS IDENTIFICADOS")
        print("="*90)
        print(f"{'TIPO':30} | {'VALOR':20} | {'LÍNEA':5} | {'COLUMNA':5}")
        print("-"*90)
        
        for token in self.tokens:
            if token.type != TokenType.EOF:
                print(f"{token.type.name:30} | {token.value:20} | {token.line:5} | {token.column:5}")
        
        print("="*90)
    
    def mostrar_errores(self) -> None:
        """
        Función secundaria: Reportar errores del compilador
        
        Muestra errores léxicos encontrados con ubicación (línea:columna)
        """
        if self.errores:
            print("\n" + "="*90)
            print("ERRORES LÉXICOS ENCONTRADOS")
            print("="*90)
            for error in self.errores:
                print(f"❌ {error}")
            print("="*90 + "\n")
        else:
            print("\n✅ No se encontraron errores léxicos\n")
    
    def mostrar_estadisticas(self) -> None:
        """Muestra estadísticas del análisis léxico"""
        total_tokens = len(self.tokens) - 1  # Excluye EOF
        print("\n" + "="*90)
        print("ESTADÍSTICAS DEL ANÁLISIS LÉXICO")
        print("="*90)
        print(f"Total de tokens: {total_tokens}")
        print(f"Total de errores: {len(self.errores)}")
        print(f"Líneas de código: {self.linea}")
        print("="*90 + "\n")


# ================================================================================
# PROGRAMA DE PRUEBA
# ================================================================================

if __name__ == "__main__":
    # Código Krispy de ejemplo
    codigo_ejemplo = """
    // Programa de ejemplo: Suma de dos números
    main() {
        /* 
        Declaración de variables
        Esto es un comentario de bloque
        */
        num num1 = 0;
        num num2 = 0;
        num suma = 0;
        
        // Entrada de datos
        sys.println("Ingrese primer número: ");
        num1 = sys.readNum();
        
        sys.println("Ingrese segundo número: ");
        num2 = sys.readNum();
        
        // Operación
        suma = num1 + num2;
        
        // Salida de datos
        sys.println("La suma es: ");
        sys.println(suma);
        
        // Condición check-otherwise
        check (suma > 10) {
            sys.println("La suma es mayor que 10");
        } otherwise {
            sys.println("La suma es menor o igual a 10");
        }
        
        // Bucle loopWhile
        loopWhile (num1 < 5) {
            num1 = num1 + 1;
        }
        
        // Bucle repeat-until
        repeat {
            num2 = num2 - 1;
        } until (num2 <= 0);
        
        // Bucle iterate
        iterate (num i = 0; i < 3; i = i + 1) {
            sys.println(i);
        }
        
        // Selección select-when
        select (suma) {
            when 5: {
                sys.println("Es cinco");
                break;
            }
            when 10: {
                sys.println("Es diez");
                break;
            }
            default: {
                sys.println("Otro número");
            }
        }
    }
    """
    
    # Crear analizador y tokenizar
    print("\n" + "="*90)
    print("ANALIZADOR LÉXICO - LENGUAJE KRISPY")
    print("="*90)
    
    analizador = AnalizadorLexico(codigo_ejemplo)
    tokens = analizador.tokenizar()
    
    # Mostrar resultados
    analizador.mostrar_tokens()
    analizador.mostrar_errores()
    analizador.mostrar_estadisticas()
    
    # Información del análisis
    print("COMPONENTES LÉXICOS RECONOCIDOS:")
    print("✓ Declaración de variables (num, deci, text, logic)")
    print("✓ Identificadores (contador, userAge, resultado123, etc.)")
    print("✓ Estructuras de control (check-otherwise, loopWhile, repeat-until, iterate)")
    print("✓ Función principal (main)")
    print("✓ Funciones de entrada/salida (sys.print, sys.println, sys.readNum, sys.readText, sys.readDeci)")
    print("✓ Asignación de datos (=)")
    print("✓ Operadores aritméticos (+, -, *, /, %)")
    print("✓ Operadores relacionales (<, >, <=, >=)")
    print("✓ Operadores de igualdad (==, !=)")
    print("✓ Operadores lógicos (&&, ||, !)")
    print("✓ Literales (números, decimales, texto, booleanos)")
    print("\nFUNCIONES SECUNDARIAS REALIZADAS:")
    print("✓ Eliminación de comentarios de línea (//) y bloque (/* */)")
    print("✓ Eliminación de espacios en blanco (espacios, TABs, saltos de línea)")
    print("✓ Relacionar errores con línea y columna del programa fuente")
    print("✓ Reporte de errores léxicos inteligible")
    print("="*90 + "\n")