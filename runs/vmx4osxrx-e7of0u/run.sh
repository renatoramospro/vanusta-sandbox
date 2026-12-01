#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4osxrx-e7of0u====="
(
  set -e
  python 'policy_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4osxrx-e7of0u exit=${code}====="
exit "$code"
