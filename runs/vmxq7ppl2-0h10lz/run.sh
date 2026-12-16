#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq7ppl2-0h10lz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq7ppl2-0h10lz exit=${code}====="
exit "$code"
