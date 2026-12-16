#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqde679-yikhly====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqde679-yikhly exit=${code}====="
exit "$code"
