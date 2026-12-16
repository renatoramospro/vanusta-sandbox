#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxptw38n-dd5kem====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxptw38n-dd5kem exit=${code}====="
exit "$code"
