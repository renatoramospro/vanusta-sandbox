#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqseg2w-6zxmjf====="
(
  set -e
  python 'analyzer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqseg2w-6zxmjf exit=${code}====="
exit "$code"
