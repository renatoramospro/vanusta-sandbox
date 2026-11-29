#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2epx35-7asp2u====="
(
  set -e
  python 'wal_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2epx35-7asp2u exit=${code}====="
exit "$code"
