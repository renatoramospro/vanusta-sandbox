#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjdvu1z-bzppsd====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjdvu1z-bzppsd exit=${code}====="
exit "$code"
