#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2ow98z-j9mo49====="
(
  set -e
  python 'gc_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2ow98z-j9mo49 exit=${code}====="
exit "$code"
