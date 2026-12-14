#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnhz6gt-ke20sa====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnhz6gt-ke20sa exit=${code}====="
exit "$code"
