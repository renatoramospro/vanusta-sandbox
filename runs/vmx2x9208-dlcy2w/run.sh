#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2x9208-dlcy2w====="
(
  set -e
  python 'impact_analyzer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2x9208-dlcy2w exit=${code}====="
exit "$code"
