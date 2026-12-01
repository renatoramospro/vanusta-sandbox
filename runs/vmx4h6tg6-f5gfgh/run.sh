#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4h6tg6-f5gfgh====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4h6tg6-f5gfgh exit=${code}====="
exit "$code"
