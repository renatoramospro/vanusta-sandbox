#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl8bg8c-8gmc99====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl8bg8c-8gmc99 exit=${code}====="
exit "$code"
