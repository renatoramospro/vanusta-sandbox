#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx265rrq-8m7yfx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx265rrq-8m7yfx exit=${code}====="
exit "$code"
