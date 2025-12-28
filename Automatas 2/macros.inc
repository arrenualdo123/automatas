; ====== ARCHIVO: macros.inc ======
; Macros para operaciones comunes del sistema

; Macro para imprimir una cadena usando DX
IMPRIMIR_CADENA_DX MACRO
    LOCAL imprimir_proc_call_site
    push ax
    push dx
    call PROC_ImprimirCadenaDX 
    pop dx
    pop ax
ENDM

; Macro para imprimir un mensaje directamente
IMPRIMIR_MSG MACRO msg_label
    LOCAL print_msg_site
    push dx
    lea dx, msg_label
    IMPRIMIR_CADENA_DX
    pop dx
ENDM

; Macro para limpiar la pantalla
LIMPIAR_PANTALLA MACRO
    LOCAL cls_site
    push ax
    mov ax, 0003h
    int 10h
    pop ax
ENDM

; Macro para pausa de tecla
PAUSA_TECLA MACRO
    LOCAL pause_site
    push ax
    mov ah, 08h
    int 21h
    pop ax
ENDM

; Macro para salto de línea
SALTO_LINEA MACRO
    IMPRIMIR_MSG newline
ENDM