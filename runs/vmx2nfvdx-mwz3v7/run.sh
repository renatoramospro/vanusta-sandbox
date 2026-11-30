#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2nfvdx-mwz3v7====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2nfvdx-mwz3v7 exit=${code}====="
exit "$code"
