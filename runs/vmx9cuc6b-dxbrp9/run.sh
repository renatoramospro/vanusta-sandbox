#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9cuc6b-dxbrp9====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9cuc6b-dxbrp9 exit=${code}====="
exit "$code"
