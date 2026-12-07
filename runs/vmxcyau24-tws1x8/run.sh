#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcyau24-tws1x8====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcyau24-tws1x8 exit=${code}====="
exit "$code"
