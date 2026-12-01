#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4jslt3-wt6c26====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4jslt3-wt6c26 exit=${code}====="
exit "$code"
