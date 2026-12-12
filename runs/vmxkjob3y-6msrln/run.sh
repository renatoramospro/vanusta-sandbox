#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkjob3y-6msrln====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkjob3y-6msrln exit=${code}====="
exit "$code"
