#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx26pv7u-150gou====="
(
  set -e
  python 'raft_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx26pv7u-150gou exit=${code}====="
exit "$code"
