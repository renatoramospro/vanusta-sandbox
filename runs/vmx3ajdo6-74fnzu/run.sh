#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3ajdo6-74fnzu====="
(
  set -e
  python 'main_resilient.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3ajdo6-74fnzu exit=${code}====="
exit "$code"
