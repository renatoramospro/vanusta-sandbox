#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgpjhno-qnyvqf====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgpjhno-qnyvqf exit=${code}====="
exit "$code"
