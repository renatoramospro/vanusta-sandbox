#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqq5ceq-nb0i22====="
(
  set -e
  python 'rpa.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqq5ceq-nb0i22 exit=${code}====="
exit "$code"
