#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2bbn9x-dsqjn6====="
(
  set -e
  python 'deadlock_model_static.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2bbn9x-dsqjn6 exit=${code}====="
exit "$code"
