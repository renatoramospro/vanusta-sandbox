#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxavpcwt-nl8f2d====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxavpcwt-nl8f2d exit=${code}====="
exit "$code"
