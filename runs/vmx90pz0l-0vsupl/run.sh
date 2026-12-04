#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx90pz0l-0vsupl====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx90pz0l-0vsupl exit=${code}====="
exit "$code"
