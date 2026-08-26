file=str(input("input the file to compile without file extention (only .ria files):\n"))+r'.ria'

FILE_SIGNATURE = b':3NYA~'

ReadLines=[]
with open(file, 'r') as file:
    for line in file:
        if(line=='\n'):
            continue
        ll=line.split('//', 1)
        lin=(ll[0]).strip()
        if((lin.strip()).split()==[]):
            continue
        # Do comment removeal then do acctual comand parsing, and also check for a blank line of just '\n' to ignore it above
        ReadLines.append((lin.strip()).split())

opcodes={
    "NOP":0, 0:"NOP",
    "ADD":1, 1:"ADD",
    "SUB":2, 2:"SUB",
    "MOV":3, 3:"MOV",
    "STR":4, 4:"STR",
    "AND":5, 5:"AND",
    "OR":6, 6:"OR",
    "XOR":7, 7:"XOR",
    "NOT":8, 8:"NOT",
    "JMP":9, 9:"JMP",
    "JEZ":10, 10:"JEZ",
    "LDI":11, 11:"LDI",
    "HLT":12, 12:"HLT",
    "OUT":13, 13:"OUT"}
DataOrganizer={
    "NOP": (False, 0),
    "ADD": (True, 332),
    "SUB": (True, 332),
    "MOV": (True, 8),
    "STR": (True, 8),
    "AND": (True, 332),
    "OR": (True, 332),
    "XOR": (True, 332),
    "NOT": (True, 0),
    "JMP": (False, 8),
    "JEZ": (True, 8),
    "LDI": (True, 8),
    "HLT": (False, 0),
    "OUT": (True, 8)}

for instr in ReadLines:
    instr[0]=opcodes[instr[0]]

for d in ReadLines:
    for i, v in enumerate(d):
        d[i]=int(v)

for ins in ReadLines:
    tv=DataOrganizer[opcodes[ins[0]]]
    ins[0]=ins[0]<<3
    if(tv[0]):
        ins[0]=ins[0]+ins[1]
        del ins[1]
    
    if(tv[1]==0):
        ins.append(0)
    elif(tv[1]==332):
        bv=((ins[1]<<3)+ins[2])<<2
        ins[1]=bv
        del ins[2]
    elif(tv[1]==8):
        pass

CompiledProgram=bytearray(len(ReadLines)*2)

ind=0
for ins in ReadLines:
    CompiledProgram[ind]=ins[0]
    ind+=1
    CompiledProgram[ind]=ins[1]
    ind+=1

#print(CompiledProgram)

outfile=input('What file should this write to (no extention):\n')+r'.cri'

CompiledProgram = FILE_SIGNATURE + CompiledProgram

with open(outfile, 'ab') as out:
    for i in CompiledProgram:
        out.write(i.to_bytes())