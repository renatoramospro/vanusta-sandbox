#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2sfaoi-ddi1aq====="
(
  set -e
  python 'debt_quantifier.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2sfaoi-ddi1aq exit=${code}====="
exit "$code"
