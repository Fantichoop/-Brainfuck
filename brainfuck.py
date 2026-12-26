import sys
from pathlib import Path

TAPE_SIZE = 30000 # Размер ленты памяти
CELL_MAX = 255 # Размер одной ячейки памяти в битах

class BrainfuckInterpreter:
    def __init__(self):
        self.tape = [0] * TAPE_SIZE # Инициализация ленты памяти      
        self.ptr = 0 # Указатель на текущую ячейку
        self.brackets = {} # Таблица соответствия открывающих и закрывающих скобок

    def prepare(self, code):
        """Проверка скобок и построение таблицы переходов."""
        stack = []
        for i, command in enumerate(code):
            if command == '[':
                stack.append(i)
            elif command == ']':
                if not stack:
                    raise RuntimeError("error: unmatched ']'")
                opening = stack.pop()

                self.brackets[opening] = i
                self.brackets[i] = opening
        if stack:
            raise RuntimeError("error: unmatched '['")

    def execute(self, code):
        """Выполнение программы Brainfuck."""
        self.prepare(code)
        ip = 0
        while ip < len(code):
            command = code[ip]
            if command == '>':
                self.ptr += 1
                if self.ptr >= TAPE_SIZE:
                    raise RuntimeError(
                        "error: tape pointer out of bounds"
                    )
            elif command == '<':
                self.ptr -= 1
                if self.ptr < 0:
                    raise RuntimeError(
                        "error: tape pointer out of bounds"
                    )
            elif command == '+':
                self.tape[self.ptr] = (
                    self.tape[self.ptr] + 1
                ) % 256
            elif command == '-':
                self.tape[self.ptr] = (
                    self.tape[self.ptr] - 1
                ) % 256
            elif command == '.':
                sys.stdout.buffer.write(
                    bytes([self.tape[self.ptr]])
                )
                sys.stdout.buffer.flush()
            elif command == ',':
                data = sys.stdin.buffer.read(1)
                if data:
                    self.tape[self.ptr] = data[0]
                else:
                    self.tape[self.ptr] = 0
            elif command == '[':
                if self.tape[self.ptr] == 0:
                    ip = self.brackets[ip]
            elif command == ']':
                if self.tape[self.ptr] != 0:
                    ip = self.brackets[ip]
        
            ip += 1 # Переход к следующей команде

def main():
    if len(sys.argv) != 2:
        print(
            f"Usage: python {Path(sys.argv[0]).name} PROGRAM.bf",
            file=sys.stderr
        )
        sys.exit(1)
    filename = Path(sys.argv[1])

    try:
        code = filename.read_text(encoding="utf-8") # Чтение исходного кода Brainfuck
        interpreter = BrainfuckInterpreter() # Создание интерпретатора
        interpreter.execute(code) # Выполнение программы

    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()