class CenProcUnit:
    def __init__(self):
        self.running = True
        self.pc = 0
        self.reg = [0] * 8  # stored in the last 3 bits after the opcode in the opcode byte then the next byte is always the operands for that operation
        self.ram = bytearray(256)
        self.CF = False

    def NOP(self):
        return 0

    def ADD(self, retreg, A, B):
        self.reg[retreg] = (self.reg[A] + self.reg[B]) & 0xff
        if (self.reg[A] + self.reg[B] > 255):
            self.CF = True
        else:
            self.CF = False
        return 0

    def SUB(self, retreg, A, B):
        if ((self.reg[A] - self.reg[B]) < 0):
            self.CF = True
            self.reg[retreg] = (self.reg[A] - self.reg[B]) + 256
        else:
            self.CF = False
            self.reg[retreg] = self.reg[A] - self.reg[B]
        return 0

    def MOV(self, retreg, cadr):
        self.reg[retreg] = self.ram[cadr]
        return 0

    def STR(self, retreg, padr):
        self.ram[padr] = self.reg[retreg]
        return 0

    def AND(self, retreg, A, B):
        self.reg[retreg] = self.reg[A] & self.reg[B]
        return 0

    def OR(self, retreg, A, B):
        self.reg[retreg] = self.reg[A] | self.reg[B]
        return 0

    def XOR(self, retreg, A, B):
        self.reg[retreg] = self.reg[A] ^ self.reg[B]
        return 0

    def NOT(self, reg):
        self.reg[reg] = (~(self.reg[reg])) & 0xff
        return 0

    def JMP(self, instruct):
        if (instruct < 129):
            self.pc = instruct * 2
        else:
            return 1
        return 0

    def JEZ(self, dreg, madr):
        if (self.reg[dreg] == 0):
            return self.JMP(madr)
        else:
            return 0

    def LDI(self, dreg, imd):
        self.reg[dreg] = imd
        return 0

    def HLT(self):
        self.running = False
        print("end of program")

    def OUT(self, preg, padr):
        print(self.reg[preg], self.ram[padr])
        return 0

    def EXECUTE(self, ins, v1=None, v2=None, v3=None):
        match ins:
            case "NOP":
                self.NOP()
            case "ADD":
                self.ADD(v1, v2, v3)
            case "SUB":
                self.SUB(v1, v2, v3)
            case "MOV":
                self.MOV(v1, v2)
            case "STR":
                self.STR(v1, v2)
            case "AND":
                self.AND(v1, v2, v3)
            case "OR":
                self.OR(v1, v2, v3)
            case "XOR":
                self.XOR(v1, v2, v3)
            case "NOT":
                self.NOT(v1)
            case "JMP":
                self.JMP(v1)
            case "JEZ":
                self.JEZ(v1, v2)
            case "LDI":
                self.LDI(v1, v2)
            case "HLT":
                self.HLT()
            case "OUT":
                self.OUT(v1, v2)
            case "ERR":
                print("an error has occurred, exiting program")
                self.HLT()

    def run(self):
        while ((self.pc < len(self.ram)) and (self.running)):
            ins = self.ram[self.pc] >> 3
            desreg = self.ram[self.pc] & 0b111  # the desreg is stored in the last 3 bits of the opcode byte
            data = self.ram[self.pc + 1]

            self.pc += 2

            # here is where I determine what to pass into EXECUTE for v1, v2, v3
            match instruction.get(ins, "ERR"):
                case "NOP":
                    v1, v2, v3 = (None, None, None)
                case "ADD":
                    v1, v2, v3 = (desreg, data >> 5, (data >> 2) & 0b000111)
                case "SUB":
                    v1, v2, v3 = (desreg, data >> 5, (data >> 2) & 0b000111)
                case "MOV":
                    v1, v2, v3 = (desreg, data, None)
                case "STR":
                    v1, v2, v3 = (desreg, data, None)
                case "AND":
                    v1, v2, v3 = (desreg, data >> 5, (data >> 2) & 0b000111)
                case "OR":
                    v1, v2, v3 = (desreg, data >> 5, (data >> 2) & 0b000111)
                case "XOR":
                    v1, v2, v3 = (desreg, data >> 5, (data >> 2) & 0b000111)
                case "NOT":
                    v1, v2, v3 = (desreg, None, None)
                case "JMP":
                    v1, v2, v3 = (data, None, None)
                case "JEZ":
                    v1, v2, v3 = (desreg, data, None)
                case "LDI":
                    v1, v2, v3 = (desreg, data, None)
                case "HLT":
                    v1, v2, v3 = (None, None, None)
                case "OUT":
                    v1, v2, v3 = (desreg, data, None)

            yield (instruction.get(ins, "ERR"), self.EXECUTE(instruction.get(ins, "ERR"), v1, v2, v3))


instruction = {
    0b00000: "NOP",  # no operation
    0b00001: "ADD",  # add R1 to R2 and store it in desreg
    0b00010: "SUB",  # subtract R1-R2 and store that in desreg
    0b00011: "MOV",  # copy the value of MemAddr to desreg
    0b00100: "STR",  # take the value of desreg and copy it to MemAddr
    0b00101: "AND",  # R1 & R2 stored in desreg
    0b00110: "OR",   # R1 | R2 -> desreg
    0b00111: "XOR",  # R1 ^ R2 -> desreg
    0b01000: "NOT",  # !desreg
    0b01001: "JMP",  # jump to MemAddr (IT HAS TO BE EVEN SO I'LL JUST COUNT BY INSTRUCTION RATHER THAN MEM ADDR SO THERE ARE 128 POSSIBLE VALUES)
    0b01010: "JEZ",  # jump to MemAddr if desreg == 0
    0b01011: "LDI",  # load an immediate, desreg = byte2
    0b01100: "HLT",  # end execution
    0b01101: "OUT"   # print the desreg and the memaddr passed in
}

cpu = CenProcUnit()

cpu.ram[0] = 0b01011000  # opcode 0b01011 (LDI), desreg = 0 (R0)
cpu.ram[1] = 5            # immediate value 5

# LDI R1, 10
cpu.ram[2] = 0b01011001  # opcode LDI, desreg = 1 (R1)
cpu.ram[3] = 10           # immediate value 10

# ADD R2, R0, R1  (R2 = R0 + R1)
cpu.ram[4] = 0b00001010  # opcode ADD, desreg = 2 (R2)
cpu.ram[5] = (0 << 5) | (1 << 2)  # R0 and R1 packed

# STR R2, 100 (store R2 into RAM[100])
cpu.ram[6] = 0b00100010  # opcode STR, desreg = 2 (R2)
cpu.ram[7] = 100         # RAM address

# OUT R2, 100  (print R2 and RAM[100])
cpu.ram[8] = 0b01101010  # opcode OUT, desreg = 2 (R2)
cpu.ram[9] = 100         # RAM address

# HLT
cpu.ram[10] = 0b01100000  # opcode HLT

cr = cpu.run()

while(cpu.running):
    print(next(cr))

print("\n\n\n")
print(cpu.reg, "\n\n\n", cpu.ram)
