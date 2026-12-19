#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuiomt8-0jkqcu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuiomt8-0jkqcu exit=${code}====="
exit "$code"
