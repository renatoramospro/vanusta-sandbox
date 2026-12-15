#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxp37olv-3s0ap0====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxp37olv-3s0ap0 exit=${code}====="
exit "$code"
