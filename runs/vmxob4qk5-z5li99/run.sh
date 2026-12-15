#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxob4qk5-z5li99====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxob4qk5-z5li99 exit=${code}====="
exit "$code"
