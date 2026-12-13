#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl7177i-tsi09m====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl7177i-tsi09m exit=${code}====="
exit "$code"
