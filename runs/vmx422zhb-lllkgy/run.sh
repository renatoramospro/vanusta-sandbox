#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx422zhb-lllkgy====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx422zhb-lllkgy exit=${code}====="
exit "$code"
