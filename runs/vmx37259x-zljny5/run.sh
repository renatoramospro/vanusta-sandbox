#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx37259x-zljny5====="
(
  set -e
  python 'temporal_query.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx37259x-zljny5 exit=${code}====="
exit "$code"
