#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxarup6i-p847ml====="
(
  set -e
  python 'integrity_check_secure.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxarup6i-p847ml exit=${code}====="
exit "$code"
