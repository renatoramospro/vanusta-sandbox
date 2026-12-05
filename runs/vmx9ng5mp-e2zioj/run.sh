#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9ng5mp-e2zioj====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9ng5mp-e2zioj exit=${code}====="
exit "$code"
