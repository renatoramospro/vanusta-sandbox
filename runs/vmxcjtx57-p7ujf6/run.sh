#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcjtx57-p7ujf6====="
(
  set -e
  python 'auth_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcjtx57-p7ujf6 exit=${code}====="
exit "$code"
