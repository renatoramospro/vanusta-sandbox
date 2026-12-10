#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxh98wus-9mrd3z====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxh98wus-9mrd3z exit=${code}====="
exit "$code"
