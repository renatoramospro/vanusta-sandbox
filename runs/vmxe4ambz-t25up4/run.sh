#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxe4ambz-t25up4====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxe4ambz-t25up4 exit=${code}====="
exit "$code"
