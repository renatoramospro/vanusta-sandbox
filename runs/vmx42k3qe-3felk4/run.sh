#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx42k3qe-3felk4====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx42k3qe-3felk4 exit=${code}====="
exit "$code"
