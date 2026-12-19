#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxuo1a0c-0qurua====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxuo1a0c-0qurua exit=${code}====="
exit "$code"
