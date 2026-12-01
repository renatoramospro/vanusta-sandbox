#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4mh670-6z5asy====="
(
  set -e
  python 'workflow_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4mh670-6z5asy exit=${code}====="
exit "$code"
