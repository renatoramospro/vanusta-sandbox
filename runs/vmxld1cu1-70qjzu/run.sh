#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxld1cu1-70qjzu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxld1cu1-70qjzu exit=${code}====="
exit "$code"
