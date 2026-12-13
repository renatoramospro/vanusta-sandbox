#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlg905d-kkqr82====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlg905d-kkqr82 exit=${code}====="
exit "$code"
