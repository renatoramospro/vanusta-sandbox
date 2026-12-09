#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgpv3w5-k6p3u6====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgpv3w5-k6p3u6 exit=${code}====="
exit "$code"
