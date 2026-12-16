#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpjtfj3-2gkrnm====="
(
  set -e
  python 'jit_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpjtfj3-2gkrnm exit=${code}====="
exit "$code"
