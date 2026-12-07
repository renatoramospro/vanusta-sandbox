#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcv2w2o-a5k8wk====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcv2w2o-a5k8wk exit=${code}====="
exit "$code"
