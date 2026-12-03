#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx7hss54-xq6bv8====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx7hss54-xq6bv8 exit=${code}====="
exit "$code"
