#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxe4ak9v-rg8w7w====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxe4ak9v-rg8w7w exit=${code}====="
exit "$code"
