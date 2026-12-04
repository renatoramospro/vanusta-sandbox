#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx8cplfq-6tq49j====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx8cplfq-6tq49j exit=${code}====="
exit "$code"
