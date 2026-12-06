#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbrn84i-nfpl6l====="
(
  set -e
  python 'telemetry_security.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbrn84i-nfpl6l exit=${code}====="
exit "$code"
