#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxck5cj5-dhistd====="
(
  set -e
  python 'auth_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxck5cj5-dhistd exit=${code}====="
exit "$code"
