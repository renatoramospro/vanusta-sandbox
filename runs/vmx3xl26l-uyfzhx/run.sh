#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3xl26l-uyfzhx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3xl26l-uyfzhx exit=${code}====="
exit "$code"
