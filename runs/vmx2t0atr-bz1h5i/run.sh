#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2t0atr-bz1h5i====="
(
  set -e
  python 'cost_model.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2t0atr-bz1h5i exit=${code}====="
exit "$code"
