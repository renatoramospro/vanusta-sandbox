#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkla1ve-9uyoib====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkla1ve-9uyoib exit=${code}====="
exit "$code"
