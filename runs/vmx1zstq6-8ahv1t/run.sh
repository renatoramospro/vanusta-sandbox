#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx1zstq6-8ahv1t====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx1zstq6-8ahv1t exit=${code}====="
exit "$code"
