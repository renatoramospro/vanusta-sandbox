#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrijnk5-l3estt====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrijnk5-l3estt exit=${code}====="
exit "$code"
