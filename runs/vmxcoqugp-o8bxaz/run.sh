#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcoqugp-o8bxaz====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcoqugp-o8bxaz exit=${code}====="
exit "$code"
