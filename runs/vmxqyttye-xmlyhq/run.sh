#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqyttye-xmlyhq====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqyttye-xmlyhq exit=${code}====="
exit "$code"
