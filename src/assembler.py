"""Assembler module for UVM Variant 13 (Stage 2)."""
import argparse
import csv
import sys
from pathlib import Path

OPCODE_LOAD = 4
OPCODE_READ = 12
OPCODE_WRITE = 13
OPCODE_SGN = 7

OPCODES = {
    "LOAD": OPCODE_LOAD,
    "READ": OPCODE_READ,
    "WRITE": OPCODE_WRITE,
    "SGN": OPCODE_SGN,
}

BYTES_PER_CMD = 5
MASK_4_BIT = 0xF
MASK_13_BIT = 0x1FFF
MASK_18_BIT = 0x3FFFF
MASK_25_BIT = 0x1FFFFFF

def parse_csv(filepath: str) -> list[dict]:
    """Parses a CSV file into intermediate representation."""
    instructions = []
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    with path.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            op = row.get("op", "").strip().upper()
            if op not in OPCODES:
                raise ValueError(f"Unknown operation: {op}")
            
            inst = {"op": op, "A": OPCODES[op]}
            for field in ["B", "C", "D"]:
                val = row.get(field)
                if val is not None and val.strip() != "":
                    inst[field] = int(val)
            instructions.append(inst)
    return instructions

def encode(inst: dict) -> int:
    """Encodes an instruction into a 40-bit integer."""
    op = inst["op"]
    a = inst["A"] & MASK_4_BIT
    b = inst.get("B", 0) & MASK_4_BIT
    c = inst.get("C", 0)
    d = inst.get("D", 0) & MASK_4_BIT

    if op == "LOAD":
        return ((c & MASK_18_BIT) << 8) | (b << 4) | a
    if op == "READ":
        return ((c & MASK_25_BIT) << 8) | (b << 4) | a
    if op == "WRITE":
        return ((c & MASK_4_BIT) << 8) | (b << 4) | a
    if op == "SGN":
        return ((d & MASK_4_BIT) << 21) | \
               ((c & MASK_13_BIT) << 8) | (b << 4) | a
    return 0

def main():
    """CLI entry point for the assembler."""
    parser = argparse.ArgumentParser(description="UVM Assembler")
    parser.add_argument("-s", "--source", required=True)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("-t", "--test", action="store_true")
    args = parser.parse_args()

    try:
        instructions = parse_csv(args.source)
        binary_data = bytearray()
        
        for i, inst in enumerate(instructions):
            encoded = encode(inst)
            binary_data.extend(encoded.to_bytes(BYTES_PER_CMD, "little"))
            
            if args.test:
                fields = [f"A={inst['A']}"]
                for f in ["B", "C", "D"]:
                    if f in inst:
                        fields.append(f"{f}={inst[f]}")
                print(f"Command {i + 1}: {', '.join(fields)}")

        with open(args.output, "wb") as f:
            f.write(binary_data)

        print(f"Assembled {len(instructions)} commands.")
        print(f"Binary size: {len(binary_data)} bytes.")

        if args.test:
            hex_str = ", ".join(f"0x{b:02X}" for b in binary_data)
            print(f"Hex: {hex_str}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()