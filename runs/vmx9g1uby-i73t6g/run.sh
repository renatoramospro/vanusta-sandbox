#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9g1uby-i73t6g====="
(
  set -e
  python 'health_monitor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9g1uby-i73t6g exit=${code}====="
exit "$code"
