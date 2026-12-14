#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnoezu0-qndnxp====="
(
  set -e
  python 'infer_hm_complete.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnoezu0-qndnxp exit=${code}====="
exit "$code"
