#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr947ij-63kfvg====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr947ij-63kfvg exit=${code}====="
exit "$code"
