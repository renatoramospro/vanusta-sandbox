#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd55k7r-a6klzr====="
(
  set -e
  python 'memory_mitigation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd55k7r-a6klzr exit=${code}====="
exit "$code"
