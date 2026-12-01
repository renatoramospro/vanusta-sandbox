#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4ty3cj-pe22ky====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4ty3cj-pe22ky exit=${code}====="
exit "$code"
