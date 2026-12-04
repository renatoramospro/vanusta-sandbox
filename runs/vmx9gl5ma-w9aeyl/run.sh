#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9gl5ma-w9aeyl====="
(
  set -e
  python 'health_monitor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9gl5ma-w9aeyl exit=${code}====="
exit "$code"
