# Mini Compiler

A Python compiler that translates a small, simplified language into x86-64 assembly.

## Example

Input:

```
a = 4
b = 2
c = a * b
b = c
if a > b
    c = a + a
else if a < b
    c = 2
else
    c = 10
return c
```

Output:

```asm
.intel_syntax noprefix
.global main


main:
    push rbp
    mov rbp, rsp
    mov DWORD PTR [rbp-4], 4
    mov DWORD PTR [rbp-8], 2
    mov edx, DWORD PTR [rbp-4]
    mov eax, DWORD PTR [rbp-8]
    imul eax, edx
    mov DWORD PTR [rbp-12], eax
    mov eax, DWORD PTR [rbp-12]
    mov DWORD PTR [rbp-8], eax
    mov eax, DWORD PTR [rbp-4]
    cmp eax, DWORD PTR [rbp-8]
    jle .L2
    mov edx, DWORD PTR [rbp-4]
    mov eax, DWORD PTR [rbp-4]
    add eax, edx
    mov DWORD PTR [rbp-12], eax
    jmp .L3
.L2:
    mov eax, DWORD PTR [rbp-4]
    cmp eax, DWORD PTR [rbp-8]
    jge .L4
    mov DWORD PTR [rbp-12], 2
    jmp .L3
.L4:
    mov DWORD PTR [rbp-12], 10
    jmp .L3
.L3:
    mov eax, DWORD PTR [rbp-12]

    pop rbp
    ret
```

## Features

- Variable assignment
- Addition, subtraction, and multiplication
- if / else if / else statements

## How it works

1. Reads the source file one line at a time
2. Uses a symbol table to give each variable a spot on the stack
3. Generates x86-64 instructions for each statement, with unique labels for branches
4. Writes a `.s` file that GCC can build

## How to run

```bash
python compile.py
gcc project.s
./a.out
echo $?
```

Requires Python 3 and GCC on an x86-64 system.

## Limitations

- One statement per branch
- No loops, functions, or nested conditionals

## Credits

Final project for a Computer Organization & Architecture course at Rhode Island College. I wrote the code; [Chris O](https://github.com/usernamergit) contributed significantly with design ideas and problem-solving.
