#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx36slov-w5zqfn====="
(
  set -e
  python 'temporal_query.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx36slov-w5zqfn exit=${code}====="
exit "$code"
