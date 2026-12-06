#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb9759u-k6gw36====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb9759u-k6gw36 exit=${code}====="
exit "$code"
