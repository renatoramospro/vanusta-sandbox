#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9xam6h-fzdoxi====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9xam6h-fzdoxi exit=${code}====="
exit "$code"
