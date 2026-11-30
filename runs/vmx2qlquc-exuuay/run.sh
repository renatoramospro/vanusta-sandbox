#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2qlquc-exuuay====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2qlquc-exuuay exit=${code}====="
exit "$code"
