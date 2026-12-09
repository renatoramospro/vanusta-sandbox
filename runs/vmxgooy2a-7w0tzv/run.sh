#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgooy2a-7w0tzv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgooy2a-7w0tzv exit=${code}====="
exit "$code"
