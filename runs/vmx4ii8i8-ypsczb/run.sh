#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4ii8i8-ypsczb====="
(
  set -e
  python 'transaction_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4ii8i8-ypsczb exit=${code}====="
exit "$code"
