#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxactzkj-3od53o====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxactzkj-3od53o exit=${code}====="
exit "$code"
