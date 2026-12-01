#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4v5tmx-v6set2====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4v5tmx-v6set2 exit=${code}====="
exit "$code"
