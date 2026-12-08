#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeig8hg-20xqeh====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeig8hg-20xqeh exit=${code}====="
exit "$code"
