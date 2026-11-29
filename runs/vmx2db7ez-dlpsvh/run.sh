#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2db7ez-dlpsvh====="
(
  set -e
  python 'myers_diff.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2db7ez-dlpsvh exit=${code}====="
exit "$code"
