#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxhkpplb-1d6x64====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxhkpplb-1d6x64 exit=${code}====="
exit "$code"
