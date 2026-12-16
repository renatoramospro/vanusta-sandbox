#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqe1ftg-lmzvf9====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqe1ftg-lmzvf9 exit=${code}====="
exit "$code"
