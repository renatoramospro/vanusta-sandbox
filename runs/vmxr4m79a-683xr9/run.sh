#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr4m79a-683xr9====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr4m79a-683xr9 exit=${code}====="
exit "$code"
