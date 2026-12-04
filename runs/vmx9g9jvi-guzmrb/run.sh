#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9g9jvi-guzmrb====="
(
  set -e
  python 'health_monitor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9g9jvi-guzmrb exit=${code}====="
exit "$code"
