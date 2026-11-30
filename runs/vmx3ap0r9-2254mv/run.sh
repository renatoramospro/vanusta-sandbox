#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3ap0r9-2254mv====="
(
  set -e
  python 'main_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3ap0r9-2254mv exit=${code}====="
exit "$code"
