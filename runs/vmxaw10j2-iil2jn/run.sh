#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxaw10j2-iil2jn====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxaw10j2-iil2jn exit=${code}====="
exit "$code"
