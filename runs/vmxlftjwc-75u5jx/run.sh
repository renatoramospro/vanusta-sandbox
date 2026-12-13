#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlftjwc-75u5jx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlftjwc-75u5jx exit=${code}====="
exit "$code"
