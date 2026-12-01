#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5ajz39-m7c2jk====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5ajz39-m7c2jk exit=${code}====="
exit "$code"
