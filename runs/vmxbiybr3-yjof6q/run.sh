#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbiybr3-yjof6q====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbiybr3-yjof6q exit=${code}====="
exit "$code"
