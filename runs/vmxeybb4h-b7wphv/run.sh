#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeybb4h-b7wphv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeybb4h-b7wphv exit=${code}====="
exit "$code"
