#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx39u5nv-ik2ykm====="
(
  set -e
  python 'dependency_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx39u5nv-ik2ykm exit=${code}====="
exit "$code"
