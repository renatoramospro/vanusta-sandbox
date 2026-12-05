#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxan4u3c-uyc5rk====="
(
  set -e
  python 'integrity_check_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxan4u3c-uyc5rk exit=${code}====="
exit "$code"
