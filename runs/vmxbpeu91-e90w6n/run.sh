#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbpeu91-e90w6n====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbpeu91-e90w6n exit=${code}====="
exit "$code"
