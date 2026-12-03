#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx7qf5o7-rf3o20====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx7qf5o7-rf3o20 exit=${code}====="
exit "$code"
