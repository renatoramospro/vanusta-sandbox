#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2ejrxl-iw51m2====="
(
  set -e
  python 'wal_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2ejrxl-iw51m2 exit=${code}====="
exit "$code"
