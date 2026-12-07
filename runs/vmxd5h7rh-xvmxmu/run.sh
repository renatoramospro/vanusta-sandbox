#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd5h7rh-xvmxmu====="
(
  set -e
  python 'memory_mitigation_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd5h7rh-xvmxmu exit=${code}====="
exit "$code"
