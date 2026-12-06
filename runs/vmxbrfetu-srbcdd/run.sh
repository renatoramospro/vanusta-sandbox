#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbrfetu-srbcdd====="
(
  set -e
  python 'telemetry_security.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbrfetu-srbcdd exit=${code}====="
exit "$code"
