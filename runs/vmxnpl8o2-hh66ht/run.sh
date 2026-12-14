#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnpl8o2-hh66ht====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnpl8o2-hh66ht exit=${code}====="
exit "$code"
