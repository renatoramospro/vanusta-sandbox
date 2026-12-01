#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4oatkz-fh90ll====="
(
  set -e
  python 'policy_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4oatkz-fh90ll exit=${code}====="
exit "$code"
