"""Assembler module for UVM Variant 13 (Stage 1)."""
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

def main():
    """CLI entry point for the assembler."""
    parser = argparse.ArgumentParser(description="UVM Assembler")
    parser.add_argument("-s", "--source", required=True)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("-t", "--test", action="store_true")
    args = parser.parse_args()

    try:
        instructions = parse_csv(args.source)
        if args.test:
            for i, inst in enumerate(instructions):
                fields = [f"A={inst['A']}"]
                for f in ["B", "C", "D"]:
                    if f in inst:
                        fields.append(f"{f}={inst[f]}")
                print(f"Command {i + 1}: {', '.join(fields)}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()