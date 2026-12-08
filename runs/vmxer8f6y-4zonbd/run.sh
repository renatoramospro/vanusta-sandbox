#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxer8f6y-4zonbd====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxer8f6y-4zonbd exit=${code}====="
exit "$code"
