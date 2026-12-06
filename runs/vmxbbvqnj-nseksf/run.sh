#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbbvqnj-nseksf====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbbvqnj-nseksf exit=${code}====="
exit "$code"
