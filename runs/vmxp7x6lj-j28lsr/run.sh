#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp7x6lj-j28lsr====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp7x6lj-j28lsr exit=${code}====="
exit "$code"
