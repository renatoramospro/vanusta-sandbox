#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqjxj6g-kzft6m====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqjxj6g-kzft6m exit=${code}====="
exit "$code"
