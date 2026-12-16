#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq5ktu4-lu3i50====="
(
  set -e
  python 'cha_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq5ktu4-lu3i50 exit=${code}====="
exit "$code"
