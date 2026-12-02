#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5wif33-j1uys5====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5wif33-j1uys5 exit=${code}====="
exit "$code"
