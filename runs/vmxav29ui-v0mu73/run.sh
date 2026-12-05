#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxav29ui-v0mu73====="
(
  set -e
  python 'integrity_check.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxav29ui-v0mu73 exit=${code}====="
exit "$code"
