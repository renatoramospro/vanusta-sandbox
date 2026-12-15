#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp67iga-s5sk02====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp67iga-s5sk02 exit=${code}====="
exit "$code"
