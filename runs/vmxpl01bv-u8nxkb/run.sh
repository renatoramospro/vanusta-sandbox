#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpl01bv-u8nxkb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpl01bv-u8nxkb exit=${code}====="
exit "$code"
