#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcdi4vo-dllcdm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcdi4vo-dllcdm exit=${code}====="
exit "$code"
