#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxown904-kc2f8i====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxown904-kc2f8i exit=${code}====="
exit "$code"
