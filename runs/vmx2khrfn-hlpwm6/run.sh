#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2khrfn-hlpwm6====="
(
  set -e
  python 'race_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2khrfn-hlpwm6 exit=${code}====="
exit "$code"
