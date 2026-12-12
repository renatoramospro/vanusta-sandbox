#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjrtaxg-jhp37n====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjrtaxg-jhp37n exit=${code}====="
exit "$code"
