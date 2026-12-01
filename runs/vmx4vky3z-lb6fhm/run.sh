#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4vky3z-lb6fhm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4vky3z-lb6fhm exit=${code}====="
exit "$code"
