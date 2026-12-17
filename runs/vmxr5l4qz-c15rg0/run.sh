#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr5l4qz-c15rg0====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr5l4qz-c15rg0 exit=${code}====="
exit "$code"
