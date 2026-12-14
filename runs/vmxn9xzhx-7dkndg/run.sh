#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxn9xzhx-7dkndg====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxn9xzhx-7dkndg exit=${code}====="
exit "$code"
