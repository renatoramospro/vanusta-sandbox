#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxky5ofx-j740r7====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxky5ofx-j740r7 exit=${code}====="
exit "$code"
