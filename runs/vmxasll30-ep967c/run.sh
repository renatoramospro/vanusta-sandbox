#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxasll30-ep967c====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxasll30-ep967c exit=${code}====="
exit "$code"
