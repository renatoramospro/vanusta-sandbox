#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqcn7ja-qure6k====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqcn7ja-qure6k exit=${code}====="
exit "$code"
