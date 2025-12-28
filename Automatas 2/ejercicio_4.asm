; EJERCICIO 4
; EXPR: ! ( ( id + id * id / id - id < num ) && ( id != id || id == id ) && ( true || false ) ) $
.model small
.stack 100h
.data
  ; Variables
  id DW 3
  num DW 7
  t1 DW 0
  t2 DW 0
  t3 DW 0
  t4 DW 0
  t5 DW 0
  t6 DW 0
  t7 DW 0
  t8 DW 0
  t9 DW 0
  t10 DW 0
  t11 DW 0
  t12 DW 0
  msg_res DB 0Dh, 0Ah, 'Resultado Final (AX): $'

.code
main PROC
  mov ax, @data
  mov ds, ax

  ; t1 = id * id
  mov ax, id
  mov bx, id
  imul bx
  mov t1, ax

  ; t2 = t1 / id
  mov ax, t1
  cwd
  mov bx, id
  idiv bx
  mov t2, ax

  ; t3 = id + t2
  mov ax, id
  add ax, t2
  mov t3, ax

  ; t4 = t3 - id
  mov ax, t3
  sub ax, id
  mov t4, ax

  ; t5 = t4 < num
  mov ax, t4
  cmp ax, num
  jl L_TRUE_0
  mov ax, 0
  jmp L_END_0
L_TRUE_0:
  mov ax, 1
L_END_0:
  mov t5, ax

  ; t6 = id != id
  mov ax, id
  cmp ax, id
  jne L_TRUE_1
  mov ax, 0
  jmp L_END_1
L_TRUE_1:
  mov ax, 1
L_END_1:
  mov t6, ax

  ; t7 = id == id
  mov ax, id
  cmp ax, id
  je L_TRUE_2
  mov ax, 0
  jmp L_END_2
L_TRUE_2:
  mov ax, 1
L_END_2:
  mov t7, ax

  ; t8 = t6 || t7
  mov ax, t6
  mov bx, t7
  or ax, bx
  mov t8, ax

  ; t9 = t5 && t8
  mov ax, t5
  mov bx, t8
  and ax, bx
  mov t9, ax

  ; t10 = 1 || 0
  mov ax, 1
  mov bx, 0
  or ax, bx
  mov t10, ax

  ; t11 = t9 && t10
  mov ax, t9
  mov bx, t10
  and ax, bx
  mov t11, ax

  ; t12 = t11 ! 
  mov ax, t11
  xor ax, 1
  and ax, 1
  mov t12, ax

  ; --- FIN ---
  mov ax, t12
  call PRINT_AX
  mov ax, 4c00h
  int 21h
main ENDP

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

END main