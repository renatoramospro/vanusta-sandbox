#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx41stct-uxbl8r====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx41stct-uxbl8r exit=${code}====="
exit "$code"
