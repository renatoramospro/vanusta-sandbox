#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl3apa8-yhet5l====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl3apa8-yhet5l exit=${code}====="
exit "$code"
