#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbmhnrr-4q1t45====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbmhnrr-4q1t45 exit=${code}====="
exit "$code"
