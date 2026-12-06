#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbm60vp-zvneby====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbm60vp-zvneby exit=${code}====="
exit "$code"
