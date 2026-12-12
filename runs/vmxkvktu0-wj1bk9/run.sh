#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxkvktu0-wj1bk9====="
(
  set -e
  python 'energy_optimizer_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxkvktu0-wj1bk9 exit=${code}====="
exit "$code"
