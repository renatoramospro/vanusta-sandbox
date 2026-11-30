#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3fgdu5-ao21r4====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3fgdu5-ao21r4 exit=${code}====="
exit "$code"
