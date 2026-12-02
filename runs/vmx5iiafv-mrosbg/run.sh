#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5iiafv-mrosbg====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5iiafv-mrosbg exit=${code}====="
exit "$code"
