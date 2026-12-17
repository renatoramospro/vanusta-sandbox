#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrnwmx7-g9iotj====="
(
  set -e
  python 'liveness.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrnwmx7-g9iotj exit=${code}====="
exit "$code"
