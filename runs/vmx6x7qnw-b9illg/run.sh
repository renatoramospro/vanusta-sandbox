#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx6x7qnw-b9illg====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx6x7qnw-b9illg exit=${code}====="
exit "$code"
