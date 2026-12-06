#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxce1edi-86nbbu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxce1edi-86nbbu exit=${code}====="
exit "$code"
