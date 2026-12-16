#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq9yw3a-3icwbj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq9yw3a-3icwbj exit=${code}====="
exit "$code"
