#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbfitsp-ylfup1====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbfitsp-ylfup1 exit=${code}====="
exit "$code"
