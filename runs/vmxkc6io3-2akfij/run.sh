#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkc6io3-2akfij====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkc6io3-2akfij exit=${code}====="
exit "$code"
