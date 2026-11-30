#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx31stcx-u4zfvw====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx31stcx-u4zfvw exit=${code}====="
exit "$code"
