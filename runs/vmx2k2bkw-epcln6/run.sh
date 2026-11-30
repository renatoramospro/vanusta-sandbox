#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2k2bkw-epcln6====="
(
  set -e
  python 'scope_tracking.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2k2bkw-epcln6 exit=${code}====="
exit "$code"
