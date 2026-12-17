#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqy2w1y-d1e2tb====="
(
  set -e
  python 'ilp_dynamic.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqy2w1y-d1e2tb exit=${code}====="
exit "$code"
