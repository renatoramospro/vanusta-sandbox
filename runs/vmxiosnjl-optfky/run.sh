#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxiosnjl-optfky====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxiosnjl-optfky exit=${code}====="
exit "$code"
