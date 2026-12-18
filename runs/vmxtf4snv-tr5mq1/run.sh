#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxtf4snv-tr5mq1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxtf4snv-tr5mq1 exit=${code}====="
exit "$code"
