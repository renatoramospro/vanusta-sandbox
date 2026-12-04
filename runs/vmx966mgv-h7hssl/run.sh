#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx966mgv-h7hssl====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx966mgv-h7hssl exit=${code}====="
exit "$code"
