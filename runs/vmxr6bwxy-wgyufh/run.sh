#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr6bwxy-wgyufh====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr6bwxy-wgyufh exit=${code}====="
exit "$code"
