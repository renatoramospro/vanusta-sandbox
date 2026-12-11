#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj09ke7-lzjwpc====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj09ke7-lzjwpc exit=${code}====="
exit "$code"
