#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx91wxkz-wf9qt0====="
(
  set -e
  python 'cache_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx91wxkz-wf9qt0 exit=${code}====="
exit "$code"
