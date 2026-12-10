#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgze3c1-rt0xqg====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgze3c1-rt0xqg exit=${code}====="
exit "$code"
