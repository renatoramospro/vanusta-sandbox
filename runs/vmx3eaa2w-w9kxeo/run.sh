#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3eaa2w-w9kxeo====="
(
  set -e
  python 'lineage_poc.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3eaa2w-w9kxeo exit=${code}====="
exit "$code"
