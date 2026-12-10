#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxgze082-362idc====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxgze082-362idc exit=${code}====="
exit "$code"
