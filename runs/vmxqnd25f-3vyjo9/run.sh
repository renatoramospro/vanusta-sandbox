#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqnd25f-3vyjo9====="
(
  set -e
  python 'analisador.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqnd25f-3vyjo9 exit=${code}====="
exit "$code"
