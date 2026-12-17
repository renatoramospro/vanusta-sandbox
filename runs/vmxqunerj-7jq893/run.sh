#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqunerj-7jq893====="
(
  set -e
  python 'cost_model.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqunerj-7jq893 exit=${code}====="
exit "$code"
