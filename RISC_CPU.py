FILE_SIGNATURE = b':3NYA~'



class CenProcUnit:
    def __init__(self):
        self.running = True
        self.pc = 256
        self.reg = bytearray(8)   # stored in the last 3 bits after the opcode in the opcode byte then the next byte is always the operands for that operation
        self.ram = bytearray(512) # 0-255 are useable by the program ROM while 256-512 are used for instructions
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
            self.reg[retreg] = ((self.reg[A] - self.reg[B]) + 256)&0xff
        else:
            self.CF = False
            self.reg[retreg] = (self.reg[A] - self.reg[B])&0xff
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
        if (instruct < 129 and instruct > -1):
            self.pc = ((instruct-1) * 2)+256
        else:
            return 1
        return 0
    def JEZ(self, dreg, madr):
        if (self.reg[dreg] == 0):
            return self.JMP(madr)
        else:
            return 0
    def LDI(self, dreg, imd):
        self.reg[dreg] = (imd & 0xff)
        return 0
    def HLT(self):
        self.running = False
        print("\nend of program")
    def OUT(self, mode, padr):
        if(mode==1):
            print(chr(self.ram[padr]), end="")
        else:
            print(self.ram[padr], end="")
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
                case "ERR":
                    print("\nAn error has occurred, exiting program!")
                    self.HLT()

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
    0b01101: "OUT"   # prin the memaddr passed in as an ascii char on 1 and the int val of memaddr passed in on 0
}

cpu = CenProcUnit()

def GetROM():
    ROM=input("What file should be loaded, include extention:\n")
    try:
        with open(ROM, 'rb') as rom:
            ROM_DATA=rom.read()
    except FileNotFoundError as error:
        print(error, "That file was not found, please try again.", sep="\n")
        return GetROM()
    ROMLEN=len(ROM_DATA)

    if(ROM_DATA[0:6] != FILE_SIGNATURE):
        print("Sorry, but, that file is unsigned, and cannot be run, try again.")
        return GetROM()
    return ROM_DATA[6:], ROMLEN

ROM_DATA, ROMLEN = GetROM()

cpu.ram[256:ROMLEN]=ROM_DATA

cr = cpu.run()

while(cpu.running):
    next(cr)