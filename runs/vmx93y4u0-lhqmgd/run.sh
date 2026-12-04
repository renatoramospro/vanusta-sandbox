#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx93y4u0-lhqmgd====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx93y4u0-lhqmgd exit=${code}====="
exit "$code"
