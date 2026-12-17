#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqwwfns-uei4jr====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqwwfns-uei4jr exit=${code}====="
exit "$code"
