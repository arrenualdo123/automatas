; ====== ARCHIVO: main.asm ======
; Programa principal con los 4 ejercicios de estructuras de control

; ====== INCLUSIÓN DE ARCHIVOS ======
INCLUDE macros.inc
INCLUDE procedimientos.inc

; ====== SEGMENTO DE PILA ======
pila SEGMENT STACK 'stack'
    db 1024 dup('stack')
pila ENDS

; ====== SEGMENTO DE DATOS ======
datos SEGMENT PARA PUBLIC 'data'
    ; ===== VARIABLES EJERCICIO 1 =====
    x_ej1 dw 10
    y_ej1 dw 5
    z_ej1 dw 3
    a_ej1 dw 20
    b_ej1 dw 8
    c_ej1 dw 15
    d_ej1 dw 3
    e_ej1 dw 10
    f_ej1 dw 4
    g_ej1 dw 7
    h_ej1 dw 7

    ; ===== VARIABLES EJERCICIO 2 =====
    contador_ej2 dw 1
    a_ej2 dw 5
    b_ej2 dw 10
    x_ej2 dw 15
    y_ej2 dw 15
    m_ej2 dw 3
    n_ej2 dw 7

    ; ===== VARIABLES EJERCICIO 3 =====
    a_ej3 dw 4
    b_ej3 dw 3
    c_ej3 dw 10
    d_ej3 dw 3
    e_ej3 dw 20
    f_ej3 dw 5
    x_ej3 dw 25
    y_ej3 dw 10
    p_ej3 dw 8
    q_ej3 dw 6
    i_ej3 dw 1

    ; ===== VARIABLES EJERCICIO 4 =====
    x_ej4 dw 50
    y_ej4 dw 10
    z_ej4 dw 5
    w_ej4 dw 2
    v_ej4 dw 8
    a_ej4 dw 3
    b_ej4 dw 7
    c_ej4 dw 4
    d_ej4 dw 4
    resultado_ej4 dw ?

    ; ===== MENSAJES DE SALIDA =====
    ; Ejercicio 1
    msg_ej1_true db 'La condicion es VERDADERA$'
    msg_ej1_true2 db 'Resultado: Se cumple al menos una de las subcondiciones$'
    msg_ej1_false db 'La condicion es FALSA$'
    msg_ej1_false2 db 'Ninguna de las subcondiciones se cumple$'

    ; Ejercicio 2
    msg_ej2_header db 'Iteracion $'
    msg_ej2_end db 'Bucle loopWhile completado$'

    ; Ejercicio 3
    msg_ej3_header db 'Evaluando expresion en bucle iterate:$'
    msg_ej3_iter db 'Iteracion $'
    msg_ej3_sep db ': $'
    msg_ej3_true db 'Condicion VERDADERA$'
    msg_ej3_false db 'Condicion FALSA$'

    ; Ejercicio 4
    msg_ej4_true db '=== RESULTADO TRUE ===$'
    msg_ej4_true2 db 'La negacion de la expresion es VERDADERA$'
    msg_ej4_true3 db 'Esto significa que la expresion original es FALSA$'
    msg_ej4_false db '=== RESULTADO FALSE ===$'
    msg_ej4_false2 db 'La negacion de la expresion es FALSA$'
    msg_ej4_false3 db 'Esto significa que la expresion original es VERDADERA$'
    msg_ej4_error db 'Error en la evaluacion$'

    ; Mensajes generales
    newline db 13, 10, '$'
    separador db '==========================================', 13, 10, '$'
    titulo_ej1 db '*** EJERCICIO 1: CHECK-OTHERWISE ***', 13, 10, '$'
    titulo_ej2 db '*** EJERCICIO 2: LOOPWHILE ***', 13, 10, '$'
    titulo_ej3 db '*** EJERCICIO 3: ITERATE ***', 13, 10, '$'
    titulo_ej4 db '*** EJERCICIO 4: SELECT-WHEN ***', 13, 10, '$'

    ; Temporales (para cálculos intermedios)
    t1 dw ?
    t2 dw ?
    t3 dw ?
    t4 dw ?
    t5 dw ?
    t6 dw ?
    t7 dw ?
    t8 dw ?
    t9 dw ?
    t10 dw ?
    temp_result dw ?

datos ENDS

; ====== SEGMENTO DE CÓDIGO ======
codigo SEGMENT PARA PUBLIC 'code'
    ASSUME cs:codigo, ds:datos, ss:pila

; ====== PROCEDIMIENTO: EJERCICIO 1 ======
; Evaluación de expresión compleja con check-otherwise
ejercicio1 PROC FAR
    push bp
    mov bp, sp
    
    IMPRIMIR_MSG separador
    IMPRIMIR_MSG titulo_ej1
    SALTO_LINEA

    ; Evaluar: ((x + y * z > a - b) && (c / d < e % f) || (g != h))
    
    ; Parte 1: y * z
    mov dx, 0
    mov ax, y_ej1
    mov bx, z_ej1
    mul bx              ; AX = y * z
    mov t1, ax
    
    ; Parte 2: x + (y * z)
    mov ax, x_ej1
    add ax, t1          ; AX = x + y * z
    mov t2, ax
    
    ; Parte 3: a - b
    mov ax, a_ej1
    sub ax, b_ej1       ; AX = a - b
    mov t3, ax
    
    ; Parte 4: (x + y * z) > (a - b)
    mov ax, t2
    cmp ax, t3
    jg ej1_cond1_true
    mov t4, 0
    jmp ej1_cond1_end
ej1_cond1_true:
    mov t4, 1
ej1_cond1_end:

    ; Parte 5: c / d
    mov dx, 0
    mov ax, c_ej1
    mov bx, d_ej1
    div bx              ; AX = c / d
    mov t5, ax
    
    ; Parte 6: e % f (módulo)
    mov dx, 0
    mov ax, e_ej1
    mov bx, f_ej1
    div bx              ; DX = e % f (resto)
    mov t6, dx
    
    ; Parte 7: (c / d) < (e % f)
    mov ax, t5
    cmp ax, t6
    jl ej1_cond2_true
    mov t7, 0
    jmp ej1_cond2_end
ej1_cond2_true:
    mov t7, 1
ej1_cond2_end:

    ; Parte 8: Primer AND -> t4 && t7
    mov ax, t4
    and ax, t7
    mov t8, ax
    
    ; Parte 9: g != h
    mov ax, g_ej1
    cmp ax, h_ej1
    jne ej1_cond3_true
    mov t9, 0
    jmp ej1_cond3_end
ej1_cond3_true:
    mov t9, 1
ej1_cond3_end:

    ; Parte 10: OR final -> t8 || t9
    mov ax, t8
    or ax, t9
    mov temp_result, ax
    
    ; Check-otherwise
    cmp temp_result, 0
    je ej1_otherwise
    
    ; Bloque TRUE
    IMPRIMIR_MSG msg_ej1_true
    SALTO_LINEA
    IMPRIMIR_MSG msg_ej1_true2
    SALTO_LINEA
    jmp ej1_end
    
ej1_otherwise:
    ; Bloque FALSE
    IMPRIMIR_MSG msg_ej1_false
    SALTO_LINEA
    IMPRIMIR_MSG msg_ej1_false2
    SALTO_LINEA
    
ej1_end:
    pop bp
    ret
ejercicio1 ENDP

; ====== PROCEDIMIENTO: EJERCICIO 2 ======
; Bucle loopWhile con break
ejercicio2 PROC FAR
    push bp
    mov bp, sp
    
    SALTO_LINEA
    IMPRIMIR_MSG separador
    IMPRIMIR_MSG titulo_ej2
    SALTO_LINEA

ej2_while_start:
    ; Evaluar condición del while:
    ; (((10 + 5) * 3 - 8 / 2 >= 20) && (a < b) || (x == y) && (m != n))
    
    ; Parte 1: 10 + 5 = 15
    mov ax, 10
    add ax, 5
    mov t1, ax
    
    ; Parte 2: 15 * 3 = 45
    mov dx, 0
    mov bx, 3
    mul bx
    mov t2, ax
    
    ; Parte 3: 8 / 2 = 4
    mov ax, 8
    mov bl, 2
    div bl              ; AL = 8 / 2
    mov ah, 0
    mov t3, ax
    
    ; Parte 4: 45 - 4 = 41
    mov ax, t2
    sub ax, t3
    mov t4, ax
    
    ; Parte 5: 41 >= 20
    mov ax, t4
    cmp ax, 20
    jge ej2_cond1_true
    mov t5, 0
    jmp ej2_cond1_end
ej2_cond1_true:
    mov t5, 1
ej2_cond1_end:

    ; Parte 6: a < b
    mov ax, a_ej2
    cmp ax, b_ej2
    jl ej2_cond2_true
    mov t6, 0
    jmp ej2_cond2_end
ej2_cond2_true:
    mov t6, 1
ej2_cond2_end:

    ; Parte 7: t5 && t6
    mov ax, t5
    and ax, t6
    mov t7, ax
    
    ; Parte 8: x == y
    mov ax, x_ej2
    cmp ax, y_ej2
    je ej2_cond3_true
    mov t8, 0
    jmp ej2_cond3_end
ej2_cond3_true:
    mov t8, 1
ej2_cond3_end:

    ; Parte 9: m != n
    mov ax, m_ej2
    cmp ax, n_ej2
    jne ej2_cond4_true
    mov t9, 0
    jmp ej2_cond4_end
ej2_cond4_true:
    mov t9, 1
ej2_cond4_end:

    ; Parte 10: t8 && t9
    mov ax, t8
    and ax, t9
    mov t10, ax
    
    ; Parte 11: t7 || t10 (condición final)
    mov ax, t7
    or ax, t10
    
    ; Si la condición es falsa, salir del bucle
    cmp ax, 0
    je ej2_while_end
    
    ; ===== CUERPO DEL BUCLE =====
    IMPRIMIR_MSG msg_ej2_header
    mov ax, contador_ej2
    call PROC_ImprimirNumeroDecimal
    SALTO_LINEA
    
    ; Modificar variables: a = a + 1
    mov ax, a_ej2
    inc ax
    mov a_ej2, ax
    
    ; contador = contador + 1
    mov ax, contador_ej2
    inc ax
    mov contador_ej2, ax
    
    ; Check para break: if (contador > 5)
    mov ax, contador_ej2
    cmp ax, 5
    jle ej2_continue
    jmp ej2_while_end   ; break
    
ej2_continue:
    jmp ej2_while_start
    
ej2_while_end:
    SALTO_LINEA
    IMPRIMIR_MSG msg_ej2_end
    SALTO_LINEA
    
    pop bp
    ret
ejercicio2 ENDP

; ====== PROCEDIMIENTO: EJERCICIO 3 ======
; Bucle iterate (for) con check interno
ejercicio3 PROC FAR
    push bp
    mov bp, sp
    
    SALTO_LINEA
    IMPRIMIR_MSG separador
    IMPRIMIR_MSG titulo_ej3
    SALTO_LINEA
    IMPRIMIR_MSG msg_ej3_header
    SALTO_LINEA
    SALTO_LINEA
    
    ; Inicializar: i = 1
    mov i_ej3, 1
    
ej3_for_start:
    ; Condición: i <= 5
    mov ax, i_ej3
    cmp ax, 5
    jg ej3_for_end
    
    ; ===== CUERPO DEL FOR =====
    ; Imprimir "Iteración i: "
    IMPRIMIR_MSG msg_ej3_iter
    mov ax, i_ej3
    call PROC_ImprimirNumeroDecimal
    IMPRIMIR_MSG msg_ej3_sep
    
    ; Evaluar expresión compleja:
    ; ((a * b + c % d <= e - f) && (true && false) || (x > y) && (p >= q))
    
    ; Parte 1: a * b
    mov dx, 0
    mov ax, a_ej3
    mov bx, b_ej3
    mul bx
    mov t1, ax
    
    ; Parte 2: c % d (módulo)
    mov dx, 0
    mov ax, c_ej3
    mov bx, d_ej3
    div bx              ; DX = resto
    mov t2, dx
    
    ; Parte 3: (a * b) + (c % d)
    mov ax, t1
    add ax, t2
    mov t3, ax
    
    ; Parte 4: e - f
    mov ax, e_ej3
    sub ax, f_ej3
    mov t4, ax
    
    ; Parte 5: t3 <= t4
    mov ax, t3
    cmp ax, t4
    jle ej3_cond1_true
    mov t5, 0
    jmp ej3_cond1_end
ej3_cond1_true:
    mov t5, 1
ej3_cond1_end:

    ; Parte 6: true && false = false (siempre 0)
    mov t6, 0
    
    ; Parte 7: t5 && t6
    mov ax, t5
    and ax, t6
    mov t7, ax
    
    ; Parte 8: x > y
    mov ax, x_ej3
    cmp ax, y_ej3
    jg ej3_cond2_true
    mov t8, 0
    jmp ej3_cond2_end
ej3_cond2_true:
    mov t8, 1
ej3_cond2_end:

    ; Parte 9: p >= q
    mov ax, p_ej3
    cmp ax, q_ej3
    jge ej3_cond3_true
    mov t9, 0
    jmp ej3_cond3_end
ej3_cond3_true:
    mov t9, 1
ej3_cond3_end:

    ; Parte 10: t8 && t9
    mov ax, t8
    and ax, t9
    mov t10, ax
    
    ; Parte 11: t7 || t10 (resultado final)
    mov ax, t7
    or ax, t10
    
    ; Check-otherwise interno
    cmp ax, 0
    je ej3_check_false
    
    IMPRIMIR_MSG msg_ej3_true
    SALTO_LINEA
    jmp ej3_check_end
    
ej3_check_false:
    IMPRIMIR_MSG msg_ej3_false
    SALTO_LINEA
    
ej3_check_end:
    ; Incremento: i = i + 1
    mov ax, i_ej3
    inc ax
    mov i_ej3, ax
    
    jmp ej3_for_start
    
ej3_for_end:
    pop bp
    ret
ejercicio3 ENDP

; ====== PROCEDIMIENTO: EJERCICIO 4 ======
; Select-when con expresión negada
ejercicio4 PROC FAR
    push bp
    mov bp, sp
    
    SALTO_LINEA
    IMPRIMIR_MSG separador
    IMPRIMIR_MSG titulo_ej4
    SALTO_LINEA
    
    ; Evaluar expresión:
    ; !((x + y * z / w - v < 100) && (a != b || c == d) && (true || false))
    
    ; Parte 1: y * z
    mov dx, 0
    mov ax, y_ej4
    mov bx, z_ej4
    mul bx
    mov t1, ax
    
    ; Parte 2: (y * z) / w
    mov dx, 0
    mov ax, t1
    mov bx, w_ej4
    div bx
    mov t2, ax
    
    ; Parte 3: x + (y * z / w)
    mov ax, x_ej4
    add ax, t2
    mov t3, ax
    
    ; Parte 4: t3 - v
    mov ax, t3
    sub ax, v_ej4
    mov t4, ax
    
    ; Parte 5: t4 < 100
    mov ax, t4
    cmp ax, 100
    jl ej4_cond1_true
    mov t5, 0
    jmp ej4_cond1_end
ej4_cond1_true:
    mov t5, 1
ej4_cond1_end:

    ; Parte 6: a != b
    mov ax, a_ej4
    cmp ax, b_ej4
    jne ej4_cond2_true
    mov t6, 0
    jmp ej4_cond2_end
ej4_cond2_true:
    mov t6, 1
ej4_cond2_end:

    ; Parte 7: c == d
    mov ax, c_ej4
    cmp ax, d_ej4
    je ej4_cond3_true
    mov t7, 0
    jmp ej4_cond3_end
ej4_cond3_true:
    mov t7, 1
ej4_cond3_end:

    ; Parte 8: t6 || t7
    mov ax, t6
    or ax, t7
    mov t8, ax
    
    ; Parte 9: true || false = true (siempre 1)
    mov t9, 1
    
    ; Parte 10: t5 && t8
    mov ax, t5
    and ax, t8
    mov t10, ax
    
    ; Parte 11: t10 && t9
    mov ax, t10
    and ax, t9
    mov temp_result, ax
    
    ; Parte 12: ! temp_result (negación)
    mov ax, temp_result
    cmp ax, 0
    je ej4_negacion_true
    mov resultado_ej4, 0
    jmp ej4_negacion_end
ej4_negacion_true:
    mov resultado_ej4, 1
ej4_negacion_end:

    ; ===== SELECT-WHEN =====
    mov ax, resultado_ej4
    
    ; when true:
    cmp ax, 1
    jne ej4_when_false
    
    IMPRIMIR_MSG msg_ej4_true
    SALTO_LINEA
    IMPRIMIR_MSG msg_ej4_true2
    SALTO_LINEA
    IMPRIMIR_MSG msg_ej4_true3
    SALTO_LINEA
    jmp ej4_select_end
    
ej4_when_false:
    ; when false:
    cmp ax, 0
    jne ej4_default
    
    IMPRIMIR_MSG msg_ej4_false
    SALTO_LINEA
    IMPRIMIR_MSG msg_ej4_false2
    SALTO_LINEA
    IMPRIMIR_MSG msg_ej4_false3
    SALTO_LINEA
    jmp ej4_select_end
    
ej4_default:
    IMPRIMIR_MSG msg_ej4_error
    SALTO_LINEA
    
ej4_select_end:
    pop bp
    ret
ejercicio4 ENDP

; ====== PROCEDIMIENTO PRINCIPAL: START ======
start PROC FAR
    ; Inicializar segmento de datos
    push ds
    mov ax, 0
    push ax
    
    mov ax, datos
    mov ds, ax
    
    ; Limpiar pantalla
    LIMPIAR_PANTALLA
    
    ; Ejecutar los 4 ejercicios
    call ejercicio1
    call ejercicio2
    call ejercicio3
    call ejercicio4
    
    ; Mensaje final y pausa
    SALTO_LINEA
    IMPRIMIR_MSG separador
    SALTO_LINEA
    PAUSA_TECLA
    
    ; Salir
    pop ax
    pop ds
    ret
start ENDP

codigo ENDS
END start