#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx46iv07-vlm4v8====="
(
  set -e
  python 'trace_generator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx46iv07-vlm4v8 exit=${code}====="
exit "$code"
