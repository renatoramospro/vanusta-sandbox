#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxo63dld-m90taw====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxo63dld-m90taw exit=${code}====="
exit "$code"
