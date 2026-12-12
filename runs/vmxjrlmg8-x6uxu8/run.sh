#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjrlmg8-x6uxu8====="
(
  set -e
  python 'verify_integrity.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjrlmg8-x6uxu8 exit=${code}====="
exit "$code"
