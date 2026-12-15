#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp3qsxj-kiaqfn====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp3qsxj-kiaqfn exit=${code}====="
exit "$code"
