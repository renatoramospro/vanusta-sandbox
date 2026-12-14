#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxntk040-wqhbbw====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxntk040-wqhbbw exit=${code}====="
exit "$code"
