#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx428owz-zvf24d====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx428owz-zvf24d exit=${code}====="
exit "$code"
