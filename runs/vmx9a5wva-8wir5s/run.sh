#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9a5wva-8wir5s====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9a5wva-8wir5s exit=${code}====="
exit "$code"
