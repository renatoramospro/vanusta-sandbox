#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2d7fiz-2bcb8l====="
(
  set -e
  python 'myers_diff.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2d7fiz-2bcb8l exit=${code}====="
exit "$code"
