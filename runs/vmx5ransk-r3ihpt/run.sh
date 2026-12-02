#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5ransk-r3ihpt====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5ransk-r3ihpt exit=${code}====="
exit "$code"
