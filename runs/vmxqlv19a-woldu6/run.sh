#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqlv19a-woldu6====="
(
  set -e
  python 'scheduler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqlv19a-woldu6 exit=${code}====="
exit "$code"
