#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxo7hdnx-9bkneo====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxo7hdnx-9bkneo exit=${code}====="
exit "$code"
