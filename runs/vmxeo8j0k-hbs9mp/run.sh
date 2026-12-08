#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeo8j0k-hbs9mp====="
(
  set -e
  python 'slow_rate_attack.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeo8j0k-hbs9mp exit=${code}====="
exit "$code"
