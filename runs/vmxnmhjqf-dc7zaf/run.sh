#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnmhjqf-dc7zaf====="
(
  set -e
  python 'vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnmhjqf-dc7zaf exit=${code}====="
exit "$code"
