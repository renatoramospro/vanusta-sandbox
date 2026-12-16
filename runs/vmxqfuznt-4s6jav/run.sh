#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqfuznt-4s6jav====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqfuznt-4s6jav exit=${code}====="
exit "$code"
