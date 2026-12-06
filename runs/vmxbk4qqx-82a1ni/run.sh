#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbk4qqx-82a1ni====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbk4qqx-82a1ni exit=${code}====="
exit "$code"
