#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4vz90a-vy5qwx====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4vz90a-vy5qwx exit=${code}====="
exit "$code"
