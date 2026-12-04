#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9n0sgp-vjjtmx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9n0sgp-vjjtmx exit=${code}====="
exit "$code"
