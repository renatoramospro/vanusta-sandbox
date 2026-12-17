#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrjapda-tgqojn====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrjapda-tgqojn exit=${code}====="
exit "$code"
