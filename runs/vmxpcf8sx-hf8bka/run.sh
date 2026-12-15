#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpcf8sx-hf8bka====="
(
  set -e
  python 'vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpcf8sx-hf8bka exit=${code}====="
exit "$code"
