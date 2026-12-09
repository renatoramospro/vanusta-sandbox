#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxfjuai1-bk9kdb====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxfjuai1-bk9kdb exit=${code}====="
exit "$code"
