#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx25ztuq-g5mvob====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx25ztuq-g5mvob exit=${code}====="
exit "$code"
