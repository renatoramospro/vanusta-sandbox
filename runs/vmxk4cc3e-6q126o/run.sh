#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxk4cc3e-6q126o====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxk4cc3e-6q126o exit=${code}====="
exit "$code"
