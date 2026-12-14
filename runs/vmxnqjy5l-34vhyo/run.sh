#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnqjy5l-34vhyo====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnqjy5l-34vhyo exit=${code}====="
exit "$code"
