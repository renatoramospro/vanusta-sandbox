#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp3f5ze-ak7ji4====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp3f5ze-ak7ji4 exit=${code}====="
exit "$code"
