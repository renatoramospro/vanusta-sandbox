#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqdtp1e-q59bou====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqdtp1e-q59bou exit=${code}====="
exit "$code"
