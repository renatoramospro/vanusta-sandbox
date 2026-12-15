#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpbw098-jld668====="
(
  set -e
  python 'vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpbw098-jld668 exit=${code}====="
exit "$code"
