#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcjidbo-a05d0b====="
(
  set -e
  python 'auth_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcjidbo-a05d0b exit=${code}====="
exit "$code"
