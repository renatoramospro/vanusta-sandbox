#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx1gtxwi-3zhf10====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx1gtxwi-3zhf10 exit=${code}====="
exit "$code"
