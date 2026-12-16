#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqp6s4g-7oxub0====="
(
  set -e
  python 'scoreboard_model.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqp6s4g-7oxub0 exit=${code}====="
exit "$code"
