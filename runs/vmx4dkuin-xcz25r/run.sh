#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4dkuin-xcz25r====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4dkuin-xcz25r exit=${code}====="
exit "$code"
