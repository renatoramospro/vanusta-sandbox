#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr30841-2c7ojs====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr30841-2c7ojs exit=${code}====="
exit "$code"
