#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4neqt0-uuphij====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4neqt0-uuphij exit=${code}====="
exit "$code"
