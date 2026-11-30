#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2qrj5h-2rm8de====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2qrj5h-2rm8de exit=${code}====="
exit "$code"
