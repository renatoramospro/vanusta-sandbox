#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqvidtm-asu5jt====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqvidtm-asu5jt exit=${code}====="
exit "$code"
