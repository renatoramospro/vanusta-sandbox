#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr8wif7-z6hg4w====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr8wif7-z6hg4w exit=${code}====="
exit "$code"
