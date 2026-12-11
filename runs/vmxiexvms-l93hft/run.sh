#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxiexvms-l93hft====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxiexvms-l93hft exit=${code}====="
exit "$code"
