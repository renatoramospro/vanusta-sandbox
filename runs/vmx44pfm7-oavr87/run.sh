#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx44pfm7-oavr87====="
(
  set -e
  python 'decision_framework.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx44pfm7-oavr87 exit=${code}====="
exit "$code"
