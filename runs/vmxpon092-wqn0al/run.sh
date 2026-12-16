#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpon092-wqn0al====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpon092-wqn0al exit=${code}====="
exit "$code"
