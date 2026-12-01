#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4pc8aj-06tss9====="
(
  set -e
  python 'policy_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4pc8aj-06tss9 exit=${code}====="
exit "$code"
