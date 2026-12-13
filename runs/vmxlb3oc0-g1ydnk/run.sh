#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlb3oc0-g1ydnk====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlb3oc0-g1ydnk exit=${code}====="
exit "$code"
