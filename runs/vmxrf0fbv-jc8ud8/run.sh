#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrf0fbv-jc8ud8====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrf0fbv-jc8ud8 exit=${code}====="
exit "$code"
