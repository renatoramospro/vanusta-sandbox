#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2nluv9-zox4bn====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2nluv9-zox4bn exit=${code}====="
exit "$code"
