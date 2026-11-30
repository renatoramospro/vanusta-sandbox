#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx31jdnm-3dl6ou====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx31jdnm-3dl6ou exit=${code}====="
exit "$code"
