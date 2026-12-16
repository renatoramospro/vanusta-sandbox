#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpevzcn-hxv18j====="
(
  set -e
  python 'instrumentation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpevzcn-hxv18j exit=${code}====="
exit "$code"
