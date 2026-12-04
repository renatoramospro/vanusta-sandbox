#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9ly6a7-227zqb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9ly6a7-227zqb exit=${code}====="
exit "$code"
