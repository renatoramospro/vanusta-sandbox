#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2dowib-cdkx9v====="
(
  set -e
  python 'myers_diff_complete.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2dowib-cdkx9v exit=${code}====="
exit "$code"
