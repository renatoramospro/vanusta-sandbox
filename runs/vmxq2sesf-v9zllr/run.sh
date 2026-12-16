#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq2sesf-v9zllr====="
(
  set -e
  python 'branch_profiler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq2sesf-v9zllr exit=${code}====="
exit "$code"
