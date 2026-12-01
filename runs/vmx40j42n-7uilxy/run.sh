#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx40j42n-7uilxy====="
(
  set -e
  python 'saga_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx40j42n-7uilxy exit=${code}====="
exit "$code"
