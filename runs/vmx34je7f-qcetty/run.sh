#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx34je7f-qcetty====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx34je7f-qcetty exit=${code}====="
exit "$code"
