#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrojtj0-kez38v====="
(
  set -e
  python 'liveness_fixed.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrojtj0-kez38v exit=${code}====="
exit "$code"
