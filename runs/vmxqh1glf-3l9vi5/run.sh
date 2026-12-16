#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqh1glf-3l9vi5====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqh1glf-3l9vi5 exit=${code}====="
exit "$code"
