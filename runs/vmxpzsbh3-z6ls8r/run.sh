#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpzsbh3-z6ls8r====="
(
  set -e
  python 'profiler_demo.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpzsbh3-z6ls8r exit=${code}====="
exit "$code"
