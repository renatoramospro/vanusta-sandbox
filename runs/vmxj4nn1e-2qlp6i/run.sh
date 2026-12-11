#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj4nn1e-2qlp6i====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj4nn1e-2qlp6i exit=${code}====="
exit "$code"
