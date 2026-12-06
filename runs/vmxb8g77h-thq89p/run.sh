#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb8g77h-thq89p====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb8g77h-thq89p exit=${code}====="
exit "$code"
