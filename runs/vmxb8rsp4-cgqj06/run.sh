#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxb8rsp4-cgqj06====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxb8rsp4-cgqj06 exit=${code}====="
exit "$code"
