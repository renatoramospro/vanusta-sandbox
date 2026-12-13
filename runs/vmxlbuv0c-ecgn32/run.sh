#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlbuv0c-ecgn32====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlbuv0c-ecgn32 exit=${code}====="
exit "$code"
