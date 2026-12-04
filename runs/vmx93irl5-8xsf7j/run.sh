#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx93irl5-8xsf7j====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx93irl5-8xsf7j exit=${code}====="
exit "$code"
