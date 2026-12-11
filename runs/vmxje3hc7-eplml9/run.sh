#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxje3hc7-eplml9====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxje3hc7-eplml9 exit=${code}====="
exit "$code"
