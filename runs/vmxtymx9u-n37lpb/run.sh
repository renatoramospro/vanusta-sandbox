#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxtymx9u-n37lpb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxtymx9u-n37lpb exit=${code}====="
exit "$code"
