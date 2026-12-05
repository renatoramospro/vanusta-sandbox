#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9nzgcw-qwwopj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9nzgcw-qwwopj exit=${code}====="
exit "$code"
