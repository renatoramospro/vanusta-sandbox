#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnjvqlt-3w7lqc====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnjvqlt-3w7lqc exit=${code}====="
exit "$code"
