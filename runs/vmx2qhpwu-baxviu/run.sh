#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2qhpwu-baxviu====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2qhpwu-baxviu exit=${code}====="
exit "$code"
