#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxiexzgl-hr60bm====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxiexzgl-hr60bm exit=${code}====="
exit "$code"
