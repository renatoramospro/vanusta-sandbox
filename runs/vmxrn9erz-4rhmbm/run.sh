#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrn9erz-4rhmbm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrn9erz-4rhmbm exit=${code}====="
exit "$code"
