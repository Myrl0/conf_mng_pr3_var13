"""Interpreter module for UVM Variant 13 (Stage 3)."""
import argparse
import json
import sys

MEMORY_SIZE = 1024
CMD_SIZE = 5
MASK_4_BIT = 0xF

class UVM:
    """Virtual Machine model."""

    def __init__(self):
        """Initialize memory arrays."""
        self.data_memory = [0] * MEMORY_SIZE
        self.program_memory = []

    def load_binary(self, path: str):
        """Loads binary file into program memory."""
        with open(path, "rb") as f:
            data = f.read()
        for i in range(0, len(data), CMD_SIZE):
            chunk = data[i:i + CMD_SIZE]
            self.program_memory.append(int.from_bytes(chunk, "little"))

    def decode(self, val: int) -> dict:
        """Decodes a 40-bit integer into fields."""
        a = val & MASK_4_BIT
        b = (val >> 4) & MASK_4_BIT
        inst = {"A": a, "B": b}
        
        if a == 4:
            inst["C"] = (val >> 8) & 0x3FFFF
        elif a == 12:
            inst["C"] = (val >> 8) & 0x1FFFFFF
        elif a == 13:
            inst["C"] = (val >> 8) & MASK_4_BIT
        elif a == 7:
            c = (val >> 8) & 0x1FFF
            inst["C"] = c - 0x2000 if c & 0x1000 else c
            inst["D"] = (val >> 21) & MASK_4_BIT
            
        return inst

    def execute(self):
        """Executes the program in program memory."""
        pc = 0
        while pc < len(self.program_memory):
            inst = self.decode(self.program_memory[pc])
            a = inst["A"]
            
            if a == 4:
                self.data_memory[inst["B"]] = inst["C"]
            elif a == 12:
                self.data_memory[inst["B"]] = self.data_memory[inst["C"]]
            elif a == 13:
                addr = self.data_memory[inst["C"]]
                self.data_memory[addr] = self.data_memory[inst["B"]]
            elif a == 7:
                val = self.data_memory[inst["B"]]
                sign = 1 if val > 0 else (-1 if val < 0 else 0)
                addr = self.data_memory[inst["D"]] + inst["C"]
                self.data_memory[addr] = sign
                
            pc += 1
    def dump_memory(self, path: str, start: int, end: int):
        """Saves a memory range to a JSON file."""
        dump = {str(addr): self.data_memory[addr] 
                for addr in range(start, end + 1)}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dump, f, indent=2)

def main():
    """CLI entry point for the interpreter."""
    parser = argparse.ArgumentParser(description="UVM Interpreter")
    parser.add_argument("-b", "--binary", required=True)
    parser.add_argument("-d", "--dump", required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    args = parser.parse_args()

    try:
        uvm = UVM()
        uvm.load_binary(args.binary)
        uvm.execute()
        uvm.dump_memory(args.dump, args.start, args.end)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()