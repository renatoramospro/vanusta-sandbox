#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr3g6jy-bwlnlf====="
(
  set -e
  python 'tbaa_demo.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr3g6jy-bwlnlf exit=${code}====="
exit "$code"
