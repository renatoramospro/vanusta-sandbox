#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2bn9fw-siy237====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2bn9fw-siy237 exit=${code}====="
exit "$code"
