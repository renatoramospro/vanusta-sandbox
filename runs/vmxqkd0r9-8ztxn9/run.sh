#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqkd0r9-8ztxn9====="
(
  set -e
  python 'analyzer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqkd0r9-8ztxn9 exit=${code}====="
exit "$code"
