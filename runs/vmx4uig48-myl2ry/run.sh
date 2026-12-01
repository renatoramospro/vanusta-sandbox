#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4uig48-myl2ry====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4uig48-myl2ry exit=${code}====="
exit "$code"
