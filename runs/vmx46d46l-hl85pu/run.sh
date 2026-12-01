#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx46d46l-hl85pu====="
(
  set -e
  python 'trace_generator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx46d46l-hl85pu exit=${code}====="
exit "$code"
