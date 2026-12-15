#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp58pvg-n8ysrs====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp58pvg-n8ysrs exit=${code}====="
exit "$code"
