#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrk5k0f-ltimmm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrk5k0f-ltimmm exit=${code}====="
exit "$code"
