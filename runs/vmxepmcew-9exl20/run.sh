#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxepmcew-9exl20====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxepmcew-9exl20 exit=${code}====="
exit "$code"
