import sys, re
def runtimeError(message): print(message); sys.exit(0)

inputFile = open('input.txt', 'r', encoding='utf-8')
outputFile = open('output.txt', 'w', encoding='utf-8')
codeFile = open('code.txt', 'r')

inputString = inputFile.read(); inputPointer, inputLength = 0, len(inputString)
code = list(map(lambda s: s.rstrip('\n').split(), codeFile.readlines()))
instructions = {l+1: (code[l] if code[l] != [] else ['None']) for l in range(len(code))}
memory = {}
pointer, line = 0, 1

def input():
	global inputPointer
	if inputPointer == inputLength: return -1  # This is not official; The author still have no idea how to read inputs character by character in stdin
	c = inputString[inputPointer]; inputPointer += 1; return ord(c)

def accessInstruction(line):
	if type(line) is not int or line <= 0: runtimeError('Instruction Access Error')
	if line not in instructions: instructions[line] = ['None']
	return instructions[line]
def memoryIndex(p):
	if type(p) is not list: runtimeError('Raw Index Error')
	i = (p[1] if p[0] else p[1] + pointer)
	if i not in memory: memory[i] = [True, 0]
	return i
def instructionIndex(p):
	if type(p) is not list: runtimeError('Raw Index Error')
	i = (p[1] if p[0] else p[1] + line)
	if i <= 0: runtimeError('Instruction Index Error')
	if i not in instructions: instructions[i] = ['None']
	return i

valuePattern = re.compile('[r]?[|]*[*]?[+-]?[0-9]+')
numberPattern = re.compile('[*]?[+-]?[0-9]+')
def evaluate(s):
	if type(s) is list: return s
	if not valuePattern.fullmatch(s): runtimeError('Evaluation Error')
	if s[0] == 'r': return s[1:]
	if s[0] == '|': p = evaluate(s[1:]); return memory[memoryIndex(p)][:]
	elif s[0] == '*': return [True, int(s[1:])]
	else: return [False, int(s)]
def numeric(s):
	if type(s) is list: return s
	if not numberPattern.fullmatch(s): runtimeError('Numeric Error')
	if s[0] == '*': return [True, int(s[1:])]
	else: return [False, int(s)]

def argumentCount(instruction):
	if instruction[0] in ['None', 'Halt']: return len(instruction) == 1
	if instruction[0] in ['Input', 'Output', 'Move', 'Toggle']: return len(instruction) == 2
	if instruction[0] in ['Set']: return len(instruction) == 3
	if instruction[0] in ['Copy', 'Argument']: return len(instruction) == 4
	runtimeError('Unknown Instruction')

# logFile = open('log.txt', 'w'); logFile.close()

while True:
	instruction = accessInstruction(line)
	if not argumentCount(instruction): runtimeError('Argument Count Error')
	if instruction[0] == 'Input':
		p = evaluate(instruction[1]); i = memoryIndex(p)
		memory[i] = [True, input()]
	elif instruction[0] == 'Output':
		p = evaluate(instruction[1]); i = memoryIndex(p)
		if not memory[i][0]: runtimeError('Absoluteness Error')
		try: print(chr(memory[i][1]), end='', file=outputFile)
		except: runtimeError('Character Error')
	elif instruction[0] == 'Move':
		p = evaluate(instruction[1]); i = memoryIndex(p)
		pointer = i
	elif instruction[0] == 'Set':
		p = evaluate(instruction[1]); i = memoryIndex(p)
		x = evaluate(instruction[2])
		if type(x) is not list: runtimeError('Raw Value Error')
		if x[0]: memory[i][1] = x[1]
		else: memory[i][1] += x[1]
	elif instruction[0] == 'Toggle':
		p = evaluate(instruction[1]); i = memoryIndex(p)
		memory[i][0] = not memory[i][0]
	elif instruction[0] == 'Copy':
		p = evaluate(instruction[1]); i = instructionIndex(p)
		q = evaluate(instruction[2]); j = instructionIndex(q)
		l = evaluate(instruction[3])
		if type(l) is not list: runtimeError('Raw Index Error')
		if l[0]: runtimeError('Relativeness Error')
		if l[1] < 0: runtimeError('Copy Length Error')
		tmp = [instructions[j+k][:] if j+k in instructions else ['None'] for k in range(l[1])]
		for k in range(l[1]): instructions[i+k] = tmp[k][:]
	elif instruction[0] == 'Argument':
		p = evaluate(instruction[1]); i = instructionIndex(p)
		q = evaluate(instruction[2])
		if type(q) is not list: runtimeError('Raw Index Error')
		if not q[0]: runtimeError('Absoluteness Error')
		if 1 > q[1] or q[1] >= len(instructions[i]): runtimeError('Argument Index Error')
		x = evaluate(instruction[3])
		if type(x) is str or x[0]: instructions[i][q[1]] = x
		else:
			y = numeric(instructions[i][q[1]])
			instructions[i][q[1]] = [y[0], y[1]+x[1]]
	elif instruction[0] == 'None': pass
	elif instruction[0] == 'Halt': break
	else: runtimeError(f'Unknown Instruction')
	# logFile = open('log.txt', 'a')
	# print("Instructions: " + str(line), file=logFile)
	# for a in instructions: print(a, instructions[a], file=logFile)
	# print("Memory:", file=logFile)
	# for a in memory: print(a, memory[a], file=logFile)
	# print(file=logFile)
	# logFile.close()
	line += 1

inputFile.close(); outputFile.close(); codeFile.close()