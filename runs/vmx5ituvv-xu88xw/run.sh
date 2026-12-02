#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5ituvv-xu88xw====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5ituvv-xu88xw exit=${code}====="
exit "$code"
