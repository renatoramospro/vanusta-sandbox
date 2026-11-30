#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2icqxv-p9ze3n====="
(
  set -e
  python 'scheduler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2icqxv-p9ze3n exit=${code}====="
exit "$code"
