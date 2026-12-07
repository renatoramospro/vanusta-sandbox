#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcoqrvq-xhg4va====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcoqrvq-xhg4va exit=${code}====="
exit "$code"
