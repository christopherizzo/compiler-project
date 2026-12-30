symbols = dict() # symbol table, keeps track of offsets from rbp
label_num = 2 # keeps track of label IDs
# list of arithmetic operations and their assembly counterparts
op_list = {
        '+' : 'add',
        '-' : 'sub',
        '*' : 'imul'
}
# logical inverses of comparison operations
comparator_list = {
        '>' : "jle",
        '<' : "jge",
        '>=' : "jl",
        '<=' : 'jg',
        '==' : 'jne',
        '!=' : 'je'
}

#replaces variables with their [rbp-X] symbol, where X is the memory offset
def symbol_lookup(op1, op2):
    op1 = symbols[op1] if op1 in symbols else op1
    op2 = symbols[op2] if op2 in symbols else op2
    return op1, op2

# converts conditional operators to assembly
def conditional_statement(ops):
    operand_1, operand_2 = symbol_lookup(ops[0], ops[2])
    comparator = comparator_list[ops[1]]
    output = [f"    mov eax, {operand_1}\n    cmp eax, {operand_2}\n",f"    {comparator} ",f".L{label_num}\n"]
    return output 

# handles logic tree, and returns index of first line after the logic block and the converted assembly code
def logic_block(start, lines):
    global label_num
    output, i, end_label = [], start, label_num
    jmp_end = f"    jmp .L{end_label}\n" 
    label_num += 1
    
    #handles the first 'if' statement separately from the rest of the block
    words = lines[i].split()
    ops = [words[1],words[2],words[3]] 
    output.extend(conditional_statement(ops))

    words = lines[i+1].split()
    output.append(assignment(words))
    output.append(jmp_end)
    i += 2

    # handles the rest of the 'else if' and 'else' statements
    while True:
        words = lines[i].split()
        # if the branch doesn't end on an 'else' statement, fix the 2nd to last label and remove the redundant label at the end
        if len(words) == 0 or words[0] not in {"if","else"}:
            output.pop()
            output[-2]= f".L{end_label}:\n"
            break

        output.append(f".L{label_num}:\n")
        label_num += 1

        if len(words) == 1: # if the branch ends on an else statement, break
            body = lines[i+1].split()
            output.append(assignment(body))
            i += 2
            break

        ops = [words[2],words[3],words[4]]
        output.extend(conditional_statement(ops))
        body = lines[i+1].split()
        output.append(assignment(body))
        output.append(jmp_end)
        i += 2

    output.append(f".L{end_label}:\n")
    return i, "".join(output)

# abstraction over assignments, keeps the logic simpler for the rest of the code
def assignment(words):
    return simple_assignment(words) if len(words) == 3 else complex_assignment(words)

# we separate assignments into two cases: ones with an operator (e.g. "+" or "*") and ones without.
# a 'simple' assignemnt has no operator
def simple_assignment(words):
    variable, operand = words[0], words[2]
    if operand in symbols:
        output = f"    mov eax, {symbols[operand]}\n    mov {symbols[variable]}, eax\n"
    else:
        output = f"    mov {symbols[variable]}, {operand}\n"
    return output

#handles assignments with an operator
def complex_assignment(words):
    variable, operator = symbols[words[0]], op_list[words[3]]
    operand_1, operand_2 = symbol_lookup( words[2], words[4])
    output = f"    mov edx, {operand_1}\n    mov eax, {operand_2}\n    {operator} eax, edx\n    mov {variable}, eax\n"
    return output

with open("input.txt", "r") as src:
    lines = src.readlines()
    for line in lines: 
        line = line.strip()
    i = 0 # we store an index that is not attached to the loop, so that we can edit where we're looking
    output = []
    for _ in range(len(lines)):
        if i >= len(lines): break
        words = lines[i].split() # break each line into words

        if len(words) == 0: # pass over blank lines
            i += 1 
            continue

        if words[0] == "return": 
            output.append(f"    mov eax, {symbols[words[1]] if words[1] in symbols else words[1]}\n")
            break

        if words[0] == "if":
            i, res = logic_block(i,lines)
            output.append(res)
            continue

        if words[0] not in symbols: 
            symbols[words[0]] = f"DWORD PTR [rbp-{(len(symbols)+1)*4}]"

        output.append(assignment(words)) 
        i += 1

    res = "".join(output)
    with open("project.s", "w") as file:
        file.write(".intel_syntax noprefix\n.global main\n\n\nmain:\n    push rbp\n    mov rbp, rsp\n")
        file.write(res)
        file.write("    pop rbp\n    ret\n")
