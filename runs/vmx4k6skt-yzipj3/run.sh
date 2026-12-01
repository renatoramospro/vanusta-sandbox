#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4k6skt-yzipj3====="
(
  set -e
  python 'deadlock_prevention.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4k6skt-yzipj3 exit=${code}====="
exit "$code"
