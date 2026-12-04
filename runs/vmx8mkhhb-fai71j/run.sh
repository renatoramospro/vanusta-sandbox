#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx8mkhhb-fai71j====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx8mkhhb-fai71j exit=${code}====="
exit "$code"
