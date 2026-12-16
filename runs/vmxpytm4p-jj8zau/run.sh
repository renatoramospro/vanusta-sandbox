#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpytm4p-jj8zau====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpytm4p-jj8zau exit=${code}====="
exit "$code"
