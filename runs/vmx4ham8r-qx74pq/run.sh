#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4ham8r-qx74pq====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4ham8r-qx74pq exit=${code}====="
exit "$code"
