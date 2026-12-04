#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9h8czh-wev9yn====="
(
  set -e
  python 'core_recovery.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9h8czh-wev9yn exit=${code}====="
exit "$code"
