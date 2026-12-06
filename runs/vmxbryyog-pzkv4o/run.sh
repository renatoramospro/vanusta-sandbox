#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxbryyog-pzkv4o====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'cryptography'
  python 'telemetry_security.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxbryyog-pzkv4o exit=${code}====="
exit "$code"
