#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrcfqo0-u9nkw7====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrcfqo0-u9nkw7 exit=${code}====="
exit "$code"
