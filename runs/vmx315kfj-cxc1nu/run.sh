#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx315kfj-cxc1nu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx315kfj-cxc1nu exit=${code}====="
exit "$code"
