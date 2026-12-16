#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq8oo5b-ygvl3i====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq8oo5b-ygvl3i exit=${code}====="
exit "$code"
