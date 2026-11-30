#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2sj42c-epydg0====="
(
  set -e
  python 'debt_quantifier.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2sj42c-epydg0 exit=${code}====="
exit "$code"
