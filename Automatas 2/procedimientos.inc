; ====== ARCHIVO: procedimientos.inc ======
; Procedimientos públicos para entrada/salida

; ====== DECLARACIONES PÚBLICAS ======
PUBLIC PROC_ImprimirCadenaDX
PUBLIC PROC_CapturarNumeroDecimal
PUBLIC PROC_ImprimirNumeroDecimal

; ====== PROCEDIMIENTO: Imprimir cadena terminada en $ ======
PROC_ImprimirCadenaDX PROC FAR
    push ax
    mov ah, 09h         ; Función DOS: imprimir cadena
    int 21h
    pop ax
    retf
PROC_ImprimirCadenaDX ENDP

; ====== PROCEDIMIENTO: Capturar número decimal desde teclado ======
PROC_CapturarNumeroDecimal PROC FAR
    push bp
    mov bp, sp
    push bx
    push cx
    push dx
    push si

    xor bx, bx          ; BX acumulará el número

input_digit_loop_captura:
    mov ah, 01h         ; Leer carácter del teclado
    int 21h

    cmp al, 0Dh         ; ¿Es Enter?
    je input_done_captura

    cmp al, '0'         ; Verificar si es dígito válido
    jl input_digit_loop_captura
    cmp al, '9'
    jg input_digit_loop_captura

    sub al, '0'         ; Convertir ASCII a número
    mov ah, 0

    ; BX = BX * 10 + nuevo_dígito
    push ax
    mov ax, bx
    mov si, 10
    mul si
    mov bx, ax
    pop ax
    add bx, ax

    jmp input_digit_loop_captura

input_done_captura:
    mov ax, bx          ; Resultado en AX
    clc

    pop si
    pop dx
    pop cx
    pop bx
    pop bp
    retf 
PROC_CapturarNumeroDecimal ENDP

; ====== PROCEDIMIENTO: Imprimir número decimal ======
PROC_ImprimirNumeroDecimal PROC FAR
    push bp
    mov bp, sp
    push ax
    push bx
    push cx
    push dx

    mov bx, 10          ; Base 10
    xor cx, cx          ; Contador de dígitos

    ; Caso especial: si AX = 0
    cmp ax, 0
    jne division_loop_imprime
    push ax
    mov dl, '0'
    mov ah, 02h
    int 21h
    pop ax
    jmp end_imprime

division_loop_imprime:
    xor dx, dx          ; Limpiar DX para división
    div bx              ; AX = AX / 10, DX = resto
    push dx             ; Guardar resto en pila
    inc cx              ; Incrementar contador
    cmp ax, 0           ; ¿Terminamos?
    jne division_loop_imprime

print_digits_imprime:
    pop dx              ; Recuperar dígito
    add dl, '0'         ; Convertir a ASCII
    mov ah, 02h         ; Imprimir carácter
    int 21h
    loop print_digits_imprime

end_imprime:
    pop dx
    pop cx
    pop bx
    pop ax
    pop bp
    retf
PROC_ImprimirNumeroDecimal ENDP