#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2thurz-b5q1fk====="
(
  set -e
  python 'capacity_planner.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2thurz-b5q1fk exit=${code}====="
exit "$code"
