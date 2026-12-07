#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcvampz-nkbdnv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcvampz-nkbdnv exit=${code}====="
exit "$code"
