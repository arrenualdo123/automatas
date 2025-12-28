; EJERCICIO 2
; EXPR: ( ( num + num ) * num - num / num >= num ) && ( id < id ) || ( id == id ) && ( id != id ) $
.model small
.stack 100h
.data
  ; Variables
  id DW 3
  num DW 1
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
  msg_res DB 0Dh, 0Ah, 'Resultado Final (AX): $'

.code
main PROC
  mov ax, @data
  mov ds, ax

  ; t1 = num + num
  mov ax, num
  add ax, num
  mov t1, ax

  ; t2 = t1 * num
  mov ax, t1
  mov bx, num
  imul bx
  mov t2, ax

  ; t3 = num / num
  mov ax, num
  cwd
  mov bx, num
  idiv bx
  mov t3, ax

  ; t4 = t2 - t3
  mov ax, t2
  sub ax, t3
  mov t4, ax

  ; t5 = t4 >= num
  mov ax, t4
  cmp ax, num
  jge L_TRUE_0
  mov ax, 0
  jmp L_END_0
L_TRUE_0:
  mov ax, 1
L_END_0:
  mov t5, ax

  ; t6 = id < id
  mov ax, id
  cmp ax, id
  jl L_TRUE_1
  mov ax, 0
  jmp L_END_1
L_TRUE_1:
  mov ax, 1
L_END_1:
  mov t6, ax

  ; t7 = t5 && t6
  mov ax, t5
  mov bx, t6
  and ax, bx
  mov t7, ax

  ; t8 = id == id
  mov ax, id
  cmp ax, id
  je L_TRUE_2
  mov ax, 0
  jmp L_END_2
L_TRUE_2:
  mov ax, 1
L_END_2:
  mov t8, ax

  ; t9 = id != id
  mov ax, id
  cmp ax, id
  jne L_TRUE_3
  mov ax, 0
  jmp L_END_3
L_TRUE_3:
  mov ax, 1
L_END_3:
  mov t9, ax

  ; t10 = t8 && t9
  mov ax, t8
  mov bx, t9
  and ax, bx
  mov t10, ax

  ; t11 = t7 || t10
  mov ax, t7
  mov bx, t10
  or ax, bx
  mov t11, ax

  ; --- FIN ---
  mov ax, t11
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