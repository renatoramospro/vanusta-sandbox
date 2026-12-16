#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpkod5u-e9ydch====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpkod5u-e9ydch exit=${code}====="
exit "$code"
