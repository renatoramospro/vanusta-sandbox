#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqge9dg-2qn5ye====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqge9dg-2qn5ye exit=${code}====="
exit "$code"
