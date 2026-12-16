#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpu3tt9-8dh5qj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpu3tt9-8dh5qj exit=${code}====="
exit "$code"
