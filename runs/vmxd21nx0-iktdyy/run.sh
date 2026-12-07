#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd21nx0-iktdyy====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd21nx0-iktdyy exit=${code}====="
exit "$code"
