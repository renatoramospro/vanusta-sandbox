#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx40t6zt-6zlqeu====="
(
  set -e
  python 'saga_simulation_final.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx40t6zt-6zlqeu exit=${code}====="
exit "$code"
