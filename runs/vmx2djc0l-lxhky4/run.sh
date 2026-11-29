#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2djc0l-lxhky4====="
(
  set -e
  python 'myers_diff_complete.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2djc0l-lxhky4 exit=${code}====="
exit "$code"
