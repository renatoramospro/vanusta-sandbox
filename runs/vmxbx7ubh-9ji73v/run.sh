#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbx7ubh-9ji73v====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbx7ubh-9ji73v exit=${code}====="
exit "$code"
