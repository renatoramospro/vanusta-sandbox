#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeu0xkn-ua9nch====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeu0xkn-ua9nch exit=${code}====="
exit "$code"
