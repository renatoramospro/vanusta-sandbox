#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqz1kfl-ewvzv6====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqz1kfl-ewvzv6 exit=${code}====="
exit "$code"
