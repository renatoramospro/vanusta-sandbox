#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgodanl-y99gej====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgodanl-y99gej exit=${code}====="
exit "$code"
