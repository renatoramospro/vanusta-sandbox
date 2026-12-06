#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbp66os-w0nxzu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbp66os-w0nxzu exit=${code}====="
exit "$code"
