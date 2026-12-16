#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpt17z3-0jcieq====="
(
  set -e
  python 'canary_limitations.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpt17z3-0jcieq exit=${code}====="
exit "$code"
