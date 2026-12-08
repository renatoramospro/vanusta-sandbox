#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeus12m-djiti1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeus12m-djiti1 exit=${code}====="
exit "$code"
