#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrhou8k-j0rqk3====="
(
  set -e
  python 'btb_monitor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrhou8k-j0rqk3 exit=${code}====="
exit "$code"
