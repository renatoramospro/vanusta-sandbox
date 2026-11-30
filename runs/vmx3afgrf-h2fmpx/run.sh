#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3afgrf-h2fmpx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3afgrf-h2fmpx exit=${code}====="
exit "$code"
