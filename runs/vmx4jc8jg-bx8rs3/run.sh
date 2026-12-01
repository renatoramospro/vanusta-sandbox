#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4jc8jg-bx8rs3====="
(
  set -e
  python 'auditor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4jc8jg-bx8rs3 exit=${code}====="
exit "$code"
