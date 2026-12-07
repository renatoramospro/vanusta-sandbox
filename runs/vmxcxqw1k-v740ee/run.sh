#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcxqw1k-v740ee====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcxqw1k-v740ee exit=${code}====="
exit "$code"
