#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxg5612b-yh4ciz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxg5612b-yh4ciz exit=${code}====="
exit "$code"
