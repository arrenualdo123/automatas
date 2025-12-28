class LRParser:
    def __init__(self):
        self.terminals = ['id', 'num', 'deci', 'text', 'true', 'false', '(', ')', '!', '-', '+', '*', '/', '%', '<', '>', '<=', '>=', '==', '!=', '&&', '||', '$']
        self.non_terminals = ['E', 'R', 'A', 'T', 'M', 'S', 'F']
        
        # Producciones de la gramática (índice 1 a 28)
        self.productions = [
            None,  # 0 no se usa
            ('E', ['E', '||', 'R']),    # 1
            ('E', ['R']),                # 2
            ('R', ['R', '&&', 'A']),     # 3
            ('R', ['A']),                # 4
            ('A', ['A', '==', 'T']),     # 5
            ('A', ['A', '!=', 'T']),     # 6
            ('A', ['T']),                # 7
            ('T', ['T', '<', 'M']),      # 8
            ('T', ['T', '>', 'M']),      # 9
            ('T', ['T', '<=', 'M']),     # 10
            ('T', ['T', '>=', 'M']),     # 11
            ('T', ['M']),                # 12
            ('M', ['M', '+', 'S']),      # 13
            ('M', ['M', '-', 'S']),      # 14
            ('M', ['S']),                # 15
            ('S', ['S', '*', 'F']),      # 16
            ('S', ['S', '/', 'F']),      # 17
            ('S', ['S', '%', 'F']),      # 18
            ('S', ['F']),                # 19
            ('F', ['(', 'E', ')']),      # 20
            ('F', ['!', 'F']),           # 21
            ('F', ['-', 'F']),           # 22
            ('F', ['id']),               # 23
            ('F', ['num']),              # 24
            ('F', ['deci']),             # 25
            ('F', ['text']),             # 26
            ('F', ['true']),             # 27
            ('F', ['false']),            # 28
        ]
        
        # Tabla ACTION
        self.action_table = {
            0: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            1: {'||': ('shift', 17), '$': ('accept',)},
            2: {')': ('reduce', 2), '&&': ('shift', 18), '||': ('reduce', 2), '$': ('reduce', 2)},
            3: {')': ('reduce', 4), '==': ('shift', 19), '!=': ('shift', 20), 
                 '&&': ('reduce', 4), '||': ('reduce', 4), '$': ('reduce', 4)},
            4: {')': ('reduce', 7), '<': ('shift', 21), '>': ('shift', 22), 
                 '<=': ('shift', 23), '>=': ('shift', 24), '==': ('reduce', 7), 
                 '!=': ('reduce', 7), '&&': ('reduce', 7), '||': ('reduce', 7), '$': ('reduce', 7)},
            5: {')': ('reduce', 12), '+': ('shift', 25), '-': ('shift', 26), 
                 '<': ('reduce', 12), '>': ('reduce', 12), '<=': ('reduce', 12), 
                 '>=': ('reduce', 12), '==': ('reduce', 12), '!=': ('reduce', 12), 
                 '&&': ('reduce', 12), '||': ('reduce', 12), '$': ('reduce', 12)},
            6: {')': ('reduce', 15), '+': ('reduce', 15), '-': ('reduce', 15), 
                 '*': ('shift', 27), '/': ('shift', 28), '%': ('shift', 29), 
                 '<': ('reduce', 15), '>': ('reduce', 15), '<=': ('reduce', 15), 
                 '>=': ('reduce', 15), '==': ('reduce', 15), '!=': ('reduce', 15), 
                 '&&': ('reduce', 15), '||': ('reduce', 15), '$': ('reduce', 15)},
            7: {')': ('reduce', 19), '+': ('reduce', 19), '-': ('reduce', 19), 
                 '*': ('reduce', 19), '/': ('reduce', 19), '%': ('reduce', 19), 
                 '<': ('reduce', 19), '>': ('reduce', 19), '<=': ('reduce', 19), 
                 '>=': ('reduce', 19), '==': ('reduce', 19), '!=': ('reduce', 19), 
                 '&&': ('reduce', 19), '||': ('reduce', 19), '$': ('reduce', 19)},
            8: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            9: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            10: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            11: {')': ('reduce', 23), '+': ('reduce', 23), '-': ('reduce', 23), 
                 '*': ('reduce', 23), '/': ('reduce', 23), '%': ('reduce', 23), 
                 '<': ('reduce', 23), '>': ('reduce', 23), '<=': ('reduce', 23), 
                 '>=': ('reduce', 23), '==': ('reduce', 23), '!=': ('reduce', 23), 
                 '&&': ('reduce', 23), '||': ('reduce', 23), '$': ('reduce', 23)},
            12: {')': ('reduce', 24), '+': ('reduce', 24), '-': ('reduce', 24), 
                 '*': ('reduce', 24), '/': ('reduce', 24), '%': ('reduce', 24), 
                 '<': ('reduce', 24), '>': ('reduce', 24), '<=': ('reduce', 24), 
                 '>=': ('reduce', 24), '==': ('reduce', 24), '!=': ('reduce', 24), 
                 '&&': ('reduce', 24), '||': ('reduce', 24), '$': ('reduce', 24)},
            13: {')': ('reduce', 25), '+': ('reduce', 25), '-': ('reduce', 25), 
                 '*': ('reduce', 25), '/': ('reduce', 25), '%': ('reduce', 25), 
                 '<': ('reduce', 25), '>': ('reduce', 25), '<=': ('reduce', 25), 
                 '>=': ('reduce', 25), '==': ('reduce', 25), '!=': ('reduce', 25), 
                 '&&': ('reduce', 25), '||': ('reduce', 25), '$': ('reduce', 25)},
            14: {')': ('reduce', 26), '+': ('reduce', 26), '-': ('reduce', 26), 
                 '*': ('reduce', 26), '/': ('reduce', 26), '%': ('reduce', 26), 
                 '<': ('reduce', 26), '>': ('reduce', 26), '<=': ('reduce', 26), 
                 '>=': ('reduce', 26), '==': ('reduce', 26), '!=': ('reduce', 26), 
                 '&&': ('reduce', 26), '||': ('reduce', 26), '$': ('reduce', 26)},
            15: {')': ('reduce', 27), '+': ('reduce', 27), '-': ('reduce', 27), 
                 '*': ('reduce', 27), '/': ('reduce', 27), '%': ('reduce', 27), 
                 '<': ('reduce', 27), '>': ('reduce', 27), '<=': ('reduce', 27), 
                 '>=': ('reduce', 27), '==': ('reduce', 27), '!=': ('reduce', 27), 
                 '&&': ('reduce', 27), '||': ('reduce', 27), '$': ('reduce', 27)},
            16: {')': ('reduce', 28), '+': ('reduce', 28), '-': ('reduce', 28), 
                 '*': ('reduce', 28), '/': ('reduce', 28), '%': ('reduce', 28), 
                 '<': ('reduce', 28), '>': ('reduce', 28), '<=': ('reduce', 28), 
                 '>=': ('reduce', 28), '==': ('reduce', 28), '!=': ('reduce', 28), 
                 '&&': ('reduce', 28), '||': ('reduce', 28), '$': ('reduce', 28)},
            17: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            18: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            19: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            20: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            21: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            22: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            23: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            24: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            25: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            26: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            27: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            28: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            29: {'id': ('shift', 11), 'num': ('shift', 12), 'deci': ('shift', 13), 
                 'text': ('shift', 14), 'true': ('shift', 15), 'false': ('shift', 16), 
                 '(': ('shift', 8), '!': ('shift', 9), '-': ('shift', 10)},
            30: {')': ('shift', 46), '||': ('shift', 17)},
            31: {')': ('reduce', 21), '+': ('reduce', 21), '-': ('reduce', 21), 
                 '*': ('reduce', 21), '/': ('reduce', 21), '%': ('reduce', 21), 
                 '<': ('reduce', 21), '>': ('reduce', 21), '<=': ('reduce', 21), 
                 '>=': ('reduce', 21), '==': ('reduce', 21), '!=': ('reduce', 21), 
                 '&&': ('reduce', 21), '||': ('reduce', 21), '$': ('reduce', 21)},
            32: {')': ('reduce', 22), '+': ('reduce', 22), '-': ('reduce', 22), 
                 '*': ('reduce', 22), '/': ('reduce', 22), '%': ('reduce', 22), 
                 '<': ('reduce', 22), '>': ('reduce', 22), '<=': ('reduce', 22), 
                 '>=': ('reduce', 22), '==': ('reduce', 22), '!=': ('reduce', 22), 
                 '&&': ('reduce', 22), '||': ('reduce', 22), '$': ('reduce', 22)},
            33: {')': ('reduce', 1), '&&': ('shift', 18), '||': ('reduce', 1), '$': ('reduce', 1)},
            34: {')': ('reduce', 3), '==': ('shift', 19), '!=': ('shift', 20), 
                 '&&': ('reduce', 3), '||': ('reduce', 3), '$': ('reduce', 3)},
            35: {')': ('reduce', 5), '<': ('shift', 21), '>': ('shift', 22), 
                 '<=': ('shift', 23), '>=': ('shift', 24), '==': ('reduce', 5), 
                 '!=': ('reduce', 5), '&&': ('reduce', 5), '||': ('reduce', 5), '$': ('reduce', 5)},
            36: {')': ('reduce', 6), '<': ('shift', 21), '>': ('shift', 22), 
                 '<=': ('shift', 23), '>=': ('shift', 24), '==': ('reduce', 6), 
                 '!=': ('reduce', 6), '&&': ('reduce', 6), '||': ('reduce', 6), '$': ('reduce', 6)},
            37: {')': ('reduce', 8), '+': ('shift', 25), '-': ('shift', 26), 
                 '<': ('reduce', 8), '>': ('reduce', 8), '<=': ('reduce', 8), 
                 '>=': ('reduce', 8), '==': ('reduce', 8), '!=': ('reduce', 8), 
                 '&&': ('reduce', 8), '||': ('reduce', 8), '$': ('reduce', 8)},
            38: {')': ('reduce', 9), '+': ('shift', 25), '-': ('shift', 26), 
                 '<': ('reduce', 9), '>': ('reduce', 9), '<=': ('reduce', 9), 
                 '>=': ('reduce', 9), '==': ('reduce', 9), '!=': ('reduce', 9), 
                 '&&': ('reduce', 9), '||': ('reduce', 9), '$': ('reduce', 9)},
            39: {')': ('reduce', 10), '+': ('shift', 25), '-': ('shift', 26), 
                  '<': ('reduce', 10), '>': ('reduce', 10), '<=': ('reduce', 10), 
                  '>=': ('reduce', 10), '==': ('reduce', 10), '!=': ('reduce', 10), 
                  '&&': ('reduce', 10), '||': ('reduce', 10), '$': ('reduce', 10)},
            40: {')': ('reduce', 11), '+': ('shift', 25), '-': ('shift', 26), 
                  '<': ('reduce', 11), '>': ('reduce', 11), '<=': ('reduce', 11), 
                  '>=': ('reduce', 11), '==': ('reduce', 11), '!=': ('reduce', 11), 
                  '&&': ('reduce', 11), '||': ('reduce', 11), '$': ('reduce', 11)},
            41: {')': ('reduce', 13), '+': ('reduce', 13), '-': ('reduce', 13), 
                  '*': ('shift', 27), '/': ('shift', 28), '%': ('shift', 29), 
                  '<': ('reduce', 13), '>': ('reduce', 13), '<=': ('reduce', 13), 
                  '>=': ('reduce', 13), '==': ('reduce', 13), '!=': ('reduce', 13), 
                  '&&': ('reduce', 13), '||': ('reduce', 13), '$': ('reduce', 13)},
            42: {')': ('reduce', 14), '+': ('reduce', 14), '-': ('reduce', 14), 
                  '*': ('shift', 27), '/': ('shift', 28), '%': ('shift', 29), 
                  '<': ('reduce', 14), '>': ('reduce', 14), '<=': ('reduce', 14), 
                  '>=': ('reduce', 14), '==': ('reduce', 14), '!=': ('reduce', 14), 
                  '&&': ('reduce', 14), '||': ('reduce', 14), '$': ('reduce', 14)},
            43: {')': ('reduce', 16), '+': ('reduce', 16), '-': ('reduce', 16), 
                  '*': ('reduce', 16), '/': ('reduce', 16), '%': ('reduce', 16), 
                  '<': ('reduce', 16), '>': ('reduce', 16), '<=': ('reduce', 16), 
                  '>=': ('reduce', 16), '==': ('reduce', 16), '!=': ('reduce', 16), 
                  '&&': ('reduce', 16), '||': ('reduce', 16), '$': ('reduce', 16)},
            44: {')': ('reduce', 17), '+': ('reduce', 17), '-': ('reduce', 17), 
                  '*': ('reduce', 17), '/': ('reduce', 17), '%': ('reduce', 17), 
                  '<': ('reduce', 17), '>': ('reduce', 17), '<=': ('reduce', 17), 
                  '>=': ('reduce', 17), '==': ('reduce', 17), '!=': ('reduce', 17), 
                  '&&': ('reduce', 17), '||': ('reduce', 17), '$': ('reduce', 17)},
            45: {')': ('reduce', 18), '+': ('reduce', 18), '-': ('reduce', 18), 
                  '*': ('reduce', 18), '/': ('reduce', 18), '%': ('reduce', 18), 
                  '<': ('reduce', 18), '>': ('reduce', 18), '<=': ('reduce', 18), 
                  '>=': ('reduce', 18), '==': ('reduce', 18), '!=': ('reduce', 18), 
                  '&&': ('reduce', 18), '||': ('reduce', 18), '$': ('reduce', 18)},
            46: {')': ('reduce', 20), '+': ('reduce', 20), '-': ('reduce', 20), 
                  '*': ('reduce', 20), '/': ('reduce', 20), '%': ('reduce', 20), 
                  '<': ('reduce', 20), '>': ('reduce', 20), '<=': ('reduce', 20), 
                  '>=': ('reduce', 20), '==': ('reduce', 20), '!=': ('reduce', 20), 
                  '&&': ('reduce', 20), '||': ('reduce', 20), '$': ('reduce', 20)}
        }
        
        # Tabla GOTO
        self.goto_table = {
            0: {'E': 1, 'R': 2, 'A': 3, 'T': 4, 'M': 5, 'S': 6, 'F': 7},
            8: {'E': 30, 'R': 2, 'A': 3, 'T': 4, 'M': 5, 'S': 6, 'F': 7},
            9: {'F': 31},
            10: {'F': 32},
            17: {'R': 33, 'A': 3, 'T': 4, 'M': 5, 'S': 6, 'F': 7},
            18: {'A': 34, 'T': 4, 'M': 5, 'S': 6, 'F': 7},
            19: {'T': 35, 'M': 5, 'S': 6, 'F': 7},
            20: {'T': 36, 'M': 5, 'S': 6, 'F': 7},
            21: {'M': 37, 'S': 6, 'F': 7},
            22: {'M': 38, 'S': 6, 'F': 7},
            23: {'M': 39, 'S': 6, 'F': 7},
            24: {'M': 40, 'S': 6, 'F': 7},
            25: {'S': 41, 'F': 7},
            26: {'S': 42, 'F': 7},
            27: {'F': 43},
            28: {'F': 44},
            29: {'F': 45}
        }
    
    def parse(self, tokens):
        stack = [0]  # Pila de estados, comenzando con el estado 0
        history = []  # Para almacenar el historial de análisis
        tokens.append('$')  # Añadir símbolo de fin de cadena
        index = 0
        
        while True:
            current_state = stack[-1]
            current_token = tokens[index]
            
            # Obtener acción de la tabla ACTION
            action = None
            if current_state in self.action_table and current_token in self.action_table[current_state]:
                action = self.action_table[current_state][current_token]
            
            # Registrar el paso actual
            stack_str = ' '.join(str(s) for s in stack)
            input_str = ' '.join(tokens[index:])
            action_str = self._get_action_string(action)
            history.append((stack_str, input_str, action_str))
            
            # Realizar la acción
            if action is None:
                raise SyntaxError(f"Error de sintaxis en estado {current_state} con token '{current_token}'")
            
            if action[0] == 'shift':
                # Desplazamiento: push del nuevo estado
                stack.append(action[1])
                index += 1
            elif action[0] == 'reduce':
                # Reducción: aplicar producción
                prod_num = action[1]
                left, right = self.productions[prod_num]
                
                # Pop de la pila (tantos elementos como símbolos en la parte derecha)
                for _ in range(len(right)):
                    stack.pop()
                
                # Obtener nuevo estado desde GOTO
                goto_state = stack[-1]
                if goto_state in self.goto_table and left in self.goto_table[goto_state]:
                    new_state = self.goto_table[goto_state][left]
                    stack.append(new_state)
                else:
                    raise SyntaxError(f"Error de GOTO en estado {goto_state} con símbolo {left}")
            elif action[0] == 'accept':
                # Aceptación: fin del análisis
                break
        
        return history
    
    def _get_action_string(self, action):
        if action is None:
            return "error"
        elif action[0] == 'shift':
            return f"s{action[1]}"
        elif action[0] == 'reduce':
            return f"r{action[1]}"
        elif action[0] == 'accept':
            return "acc"
        else:
            return "unknown"


def main():
    parser = LRParser()
    
    # Ejemplo de uso con la expresión proporcionada
    tokens = ['(', '(', 'id', '+', 'id', '*', 'id', '>', 'id', '-', 'id', ')', '&&', 
              '(', 'id', '/', 'id', '<', 'id', '%', 'id', ')', '||', 
              '(', 'id', '!=', 'id', ')', ')', '$']
    
    print("Análisis sintáctico de la expresión:")
    print("( ( id + id * id > id - id ) && ( id / id < id % id ) || ( id != id ) )")
    print("\nTabla de análisis:\n")
    print("PILA".ljust(20) + "ENTRADA".ljust(50) + "ACCIÓN")
    print("-" * 80)
    
    try:
        history = parser.parse(tokens.copy())
        for stack, input_str, action in history:
            print(f"{stack.ljust(20)}{input_str.ljust(50)}{action}")
        print("\n¡Análisis completado con éxito! La expresión es sintácticamente correcta.")
    except SyntaxError as e:
        print(f"\nError de sintaxis: {e}")


if __name__ == "__main__":
    main()