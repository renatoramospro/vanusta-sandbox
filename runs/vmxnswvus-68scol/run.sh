#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnswvus-68scol====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnswvus-68scol exit=${code}====="
exit "$code"
