#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcxqx56-89e890====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcxqx56-89e890 exit=${code}====="
exit "$code"
