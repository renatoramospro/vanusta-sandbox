#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2sox49-0tikqh====="
(
  set -e
  python 'debt_quantifier.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2sox49-0tikqh exit=${code}====="
exit "$code"
