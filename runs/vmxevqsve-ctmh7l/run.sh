#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxevqsve-ctmh7l====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxevqsve-ctmh7l exit=${code}====="
exit "$code"
