#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxew688e-d97ij6====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxew688e-d97ij6 exit=${code}====="
exit "$code"
