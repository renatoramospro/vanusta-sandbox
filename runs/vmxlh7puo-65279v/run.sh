#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxlh7puo-65279v====="
(
  set -e
  python 'jit_vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxlh7puo-65279v exit=${code}====="
exit "$code"
