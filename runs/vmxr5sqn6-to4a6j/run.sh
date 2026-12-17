#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr5sqn6-to4a6j====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr5sqn6-to4a6j exit=${code}====="
exit "$code"
