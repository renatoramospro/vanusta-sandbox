#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqlnlii-eseh3i====="
(
  set -e
  python 'scheduler.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqlnlii-eseh3i exit=${code}====="
exit "$code"
