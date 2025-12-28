.MODEL SMALL
.STACK 100H     ; Declaración de la Pila

.DATA
    ; ==========================================================
    ; 1. DECLARACIÓN DE VARIABLES (Valores de prueba)
    ; ((5+3)*4 - 10/2 >= 25) && (10 < 20) || (30 = 30 && 40 != 50)  
    ; Resultado: TRUE
    ; ==========================================================
    num1  DW 5
    num2  DW 3
    num3  DW 4
    num4  DW 10
    num5  DW 2
    num6  DW 25  
    
    idA   DW 10  
    idB   DW 20  
    
    idC   DW 30  
    idD   DW 30  
    
    idE   DW 40  
    idF   DW 50  
    
    RESULTADO DW ? 
    msg_true  DB 13, 10, 'Resultado Final: 1 (True)$' 
    msg_false DB 13, 10, 'Resultado Final: 0 (False)$'

.CODE
MAIN PROC
    MOV AX, @DATA
    MOV DS, AX
    
    ; ==========================================================
    ; PARTE 1: Calculo Aritmético y Primer Relacional
    ; ( (num1+num2)*num3 - num4/num5 >= num6 )
    ; ==========================================================
    
    ; T1 = num1 + num2
    MOV AX, num1     
    ADD AX, num2     
    MOV CX, AX       ; CX = 8
    
    ; T2 = T1 * num3
    MOV AX, CX       
    IMUL num3        ; AX = 32
    MOV BX, AX       ; BX guarda el LHS temporal (32)
    
    ; T3 = num4 / num5
    MOV AX, num4
    CWD              
    IDIV num5        ; AX = 5
    
    ; T4 = T2 - T3 (LHS final: 32 - 5 = 27)
    SUB BX, AX       
    
    ; Comparación: ¿BX >= num6? (27 >= 25)
    CMP BX, num6
    JL L_OR_CHECK    ; Si es Menor (FALSO), saltar al OR.

    ; ------------------------------------------------
    ; PARTE 2: && ( idA < idB )
    ; ------------------------------------------------
    
    ; Comparación: ¿idA < idB? (10 < 20)
    MOV AX, idA
    CMP AX, idB
    JGE L_OR_CHECK   ; Si es Mayor o Igual (FALSO), saltar al OR.

    ; Si llega aquí, Bloque 1 AND Bloque 2 es TRUE. Cortocircuito.
    JMP L_TRUE      

    ; ==========================================================
    ; PARTE 3: || ( idC == idD && idE != idF )
    ; Etiqueta L_OR_CHECK: Comienza la evaluación del OR
    ; ==========================================================
L_OR_CHECK:

    ; Evaluación interna 3A: idC == idD (30 == 30)
    MOV AX, idC
    CMP AX, idD
    JNE L_OR_FALSE   ; Si es DIFERENTE (FALSO), saltar al fin FALSO.

    ; Evaluación interna 3B: && idE != idF (40 != 50)
    MOV AX, idE
    CMP AX, idF
    JE L_OR_FALSE    ; Si es IGUAL (FALSO), saltar al fin FALSO.
    
    ; Si llega aquí, el Bloque OR es TRUE.
    JMP L_TRUE

    ; ------------------------------------------------
    ; RESULTADO FINAL
    ; ------------------------------------------------
L_OR_FALSE:
    ; Si el OR completo fue FALSO (cae aquí)
    JMP L_FALSE

L_TRUE:
    MOV RESULTADO, 1
    MOV DX, OFFSET msg_true
    JMP L_FIN

L_FALSE:
    MOV RESULTADO, 0
    MOV DX, OFFSET msg_false

L_FIN:
    ; Función de Impresión
    MOV AH, 09H
    INT 21H
    
    ; Terminar programa
    MOV AH, 4Ch
    INT 21h

MAIN ENDP
END