#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkft5oa-f89ksv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkft5oa-f89ksv exit=${code}====="
exit "$code"
