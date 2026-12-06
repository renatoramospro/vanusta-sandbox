#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbvlwi1-os7rwy====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbvlwi1-os7rwy exit=${code}====="
exit "$code"
