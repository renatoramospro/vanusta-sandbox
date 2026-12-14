#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnpx2ym-fkhtxa====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnpx2ym-fkhtxa exit=${code}====="
exit "$code"
