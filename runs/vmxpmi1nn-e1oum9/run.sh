#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpmi1nn-e1oum9====="
(
  set -e
  python 'deopt_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpmi1nn-e1oum9 exit=${code}====="
exit "$code"
