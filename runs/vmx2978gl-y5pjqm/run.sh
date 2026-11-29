#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2978gl-y5pjqm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2978gl-y5pjqm exit=${code}====="
exit "$code"
