#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxobzmmm-efr8rv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxobzmmm-efr8rv exit=${code}====="
exit "$code"
