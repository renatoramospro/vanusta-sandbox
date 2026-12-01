#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4svbrc-qr7728====="
(
  set -e
  python 'core_processor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4svbrc-qr7728 exit=${code}====="
exit "$code"
