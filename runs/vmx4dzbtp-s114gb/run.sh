#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4dzbtp-s114gb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4dzbtp-s114gb exit=${code}====="
exit "$code"
