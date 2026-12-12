#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkxpzwp-c1o3dt====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkxpzwp-c1o3dt exit=${code}====="
exit "$code"
