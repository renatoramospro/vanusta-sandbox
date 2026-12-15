#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxogdr0c-b13ybt====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxogdr0c-b13ybt exit=${code}====="
exit "$code"
