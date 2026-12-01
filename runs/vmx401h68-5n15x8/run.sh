#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx401h68-5n15x8====="
(
  set -e
  python 'health_checker.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx401h68-5n15x8 exit=${code}====="
exit "$code"
