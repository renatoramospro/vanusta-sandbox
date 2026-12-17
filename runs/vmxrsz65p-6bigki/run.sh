#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrsz65p-6bigki====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrsz65p-6bigki exit=${code}====="
exit "$code"
