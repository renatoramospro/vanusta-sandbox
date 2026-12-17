#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr89qfu-j6bn5i====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr89qfu-j6bn5i exit=${code}====="
exit "$code"
