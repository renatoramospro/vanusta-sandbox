#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxee5oxq-n870u3====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxee5oxq-n870u3 exit=${code}====="
exit "$code"
