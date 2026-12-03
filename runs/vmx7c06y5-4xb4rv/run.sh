#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx7c06y5-4xb4rv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx7c06y5-4xb4rv exit=${code}====="
exit "$code"
