#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeehdta-284bmr====="
(
  set -e
  python 'poc_analyzer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeehdta-284bmr exit=${code}====="
exit "$code"
