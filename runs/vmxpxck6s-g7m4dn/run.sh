#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpxck6s-g7m4dn====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpxck6s-g7m4dn exit=${code}====="
exit "$code"
