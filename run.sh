#!/bin/bash

echo "=== Пример 1 ==="
python3 -m src.assembler -s tests/test_1.csv -o out1.bin -t
python3 -m src.interpreter -b out1.bin -d out1.json --start 100 --end 105
cat out1.json
echo -e "\n"

echo "=== Пример 2 ==="
python3 -m src.assembler -s tests/test_2.csv -o out2.bin
python3 -m src.interpreter -b out2.bin -d out2.json --start 100 --end 105
cat out2.json
echo -e "\n"

echo "=== Пример 3 ==="
python3 -m src.assembler -s tests/test_3.csv -o out3.bin
python3 -m src.interpreter -b out3.bin -d out3.json --start 100 --end 105
cat out3.json
echo -e "\n"