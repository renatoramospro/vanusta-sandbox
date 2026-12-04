#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9b8a0b-g6ukww====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9b8a0b-g6ukww exit=${code}====="
exit "$code"
