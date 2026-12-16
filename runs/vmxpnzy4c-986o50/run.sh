#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpnzy4c-986o50====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpnzy4c-986o50 exit=${code}====="
exit "$code"
