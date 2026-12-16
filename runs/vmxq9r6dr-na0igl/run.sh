#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq9r6dr-na0igl====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq9r6dr-na0igl exit=${code}====="
exit "$code"
