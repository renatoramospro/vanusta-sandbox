#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqpxo35-y4pxhg====="
(
  set -e
  python 'rpa.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqpxo35-y4pxhg exit=${code}====="
exit "$code"
