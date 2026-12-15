#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxo3isnr-xb1gew====="
(
  set -e
  python 'shadow_stack_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxo3isnr-xb1gew exit=${code}====="
exit "$code"
