#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5j4854-8k1wu2====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5j4854-8k1wu2 exit=${code}====="
exit "$code"
