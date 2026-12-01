#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4l1mr2-yh9ohx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4l1mr2-yh9ohx exit=${code}====="
exit "$code"
