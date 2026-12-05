#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxajldjv-g74k9y====="
(
  set -e
  python 'server_logic.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxajldjv-g74k9y exit=${code}====="
exit "$code"
