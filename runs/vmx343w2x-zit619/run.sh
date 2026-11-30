#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx343w2x-zit619====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx343w2x-zit619 exit=${code}====="
exit "$code"
