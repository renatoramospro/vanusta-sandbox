#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxah0ud4-7393m0====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxah0ud4-7393m0 exit=${code}====="
exit "$code"
