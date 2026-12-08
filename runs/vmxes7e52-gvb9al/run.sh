#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxes7e52-gvb9al====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxes7e52-gvb9al exit=${code}====="
exit "$code"
