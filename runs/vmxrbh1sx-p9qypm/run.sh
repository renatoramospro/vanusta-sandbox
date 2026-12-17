#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrbh1sx-p9qypm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrbh1sx-p9qypm exit=${code}====="
exit "$code"
