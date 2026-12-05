#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxalf789-p7rqh4====="
(
  set -e
  python 'rate_limiter.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxalf789-p7rqh4 exit=${code}====="
exit "$code"
