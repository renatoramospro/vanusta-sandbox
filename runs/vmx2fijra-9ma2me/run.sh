#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2fijra-9ma2me====="
(
  set -e
  python 'cache_system.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2fijra-9ma2me exit=${code}====="
exit "$code"
