#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcb4d15-607ice====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcb4d15-607ice exit=${code}====="
exit "$code"
