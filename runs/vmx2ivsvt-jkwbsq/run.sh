#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2ivsvt-jkwbsq====="
(
  set -e
  python 'nl_synthesis_python.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2ivsvt-jkwbsq exit=${code}====="
exit "$code"
