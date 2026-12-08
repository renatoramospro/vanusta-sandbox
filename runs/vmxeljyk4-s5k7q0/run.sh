#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeljyk4-s5k7q0====="
(
  set -e
  python 'gateway_logic.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeljyk4-s5k7q0 exit=${code}====="
exit "$code"
