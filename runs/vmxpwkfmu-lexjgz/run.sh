#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpwkfmu-lexjgz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpwkfmu-lexjgz exit=${code}====="
exit "$code"
