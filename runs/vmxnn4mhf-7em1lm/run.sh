#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnn4mhf-7em1lm====="
(
  set -e
  python 'vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnn4mhf-7em1lm exit=${code}====="
exit "$code"
