#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqoywnf-sj7lka====="
(
  set -e
  python 'latency_model.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqoywnf-sj7lka exit=${code}====="
exit "$code"
