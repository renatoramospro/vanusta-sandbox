#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx36wgk8-skei17====="
(
  set -e
  python 'temporal_query.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx36wgk8-skei17 exit=${code}====="
exit "$code"
