#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx40yqtx-lmun1e====="
(
  set -e
  python 'saga_simulation_final.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx40yqtx-lmun1e exit=${code}====="
exit "$code"
