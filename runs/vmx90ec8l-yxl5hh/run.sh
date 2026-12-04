#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx90ec8l-yxl5hh====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx90ec8l-yxl5hh exit=${code}====="
exit "$code"
