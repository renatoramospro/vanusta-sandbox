#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbzw5l9-y0zb0a====="
(
  set -e
  python 'session_filter.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbzw5l9-y0zb0a exit=${code}====="
exit "$code"
