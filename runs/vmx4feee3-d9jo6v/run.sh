#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4feee3-d9jo6v====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4feee3-d9jo6v exit=${code}====="
exit "$code"
