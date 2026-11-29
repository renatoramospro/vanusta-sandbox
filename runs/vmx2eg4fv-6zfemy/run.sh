#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2eg4fv-6zfemy====="
(
  set -e
  python 'wal_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2eg4fv-6zfemy exit=${code}====="
exit "$code"
