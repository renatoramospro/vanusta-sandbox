#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcijhcr-15zoyc====="
(
  set -e
  python 'rbac_auditor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcijhcr-15zoyc exit=${code}====="
exit "$code"
