#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq1lx0u-whgr2v====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq1lx0u-whgr2v exit=${code}====="
exit "$code"
