#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxku6jto-zmg2ug====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxku6jto-zmg2ug exit=${code}====="
exit "$code"
