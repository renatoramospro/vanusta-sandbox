#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqmebwd-jvf8a5====="
(
  set -e
  python 'scheduler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqmebwd-jvf8a5 exit=${code}====="
exit "$code"
