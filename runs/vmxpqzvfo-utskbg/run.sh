#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpqzvfo-utskbg====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpqzvfo-utskbg exit=${code}====="
exit "$code"
