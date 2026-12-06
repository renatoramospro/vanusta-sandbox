#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbbg9kh-cebc6g====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbbg9kh-cebc6g exit=${code}====="
exit "$code"
