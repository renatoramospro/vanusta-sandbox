#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpns50l-1zlg05====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpns50l-1zlg05 exit=${code}====="
exit "$code"
