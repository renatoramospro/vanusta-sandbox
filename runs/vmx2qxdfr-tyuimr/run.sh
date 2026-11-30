#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2qxdfr-tyuimr====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2qxdfr-tyuimr exit=${code}====="
exit "$code"
