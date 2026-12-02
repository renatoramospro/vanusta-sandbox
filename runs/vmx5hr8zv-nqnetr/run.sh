#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5hr8zv-nqnetr====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5hr8zv-nqnetr exit=${code}====="
exit "$code"
