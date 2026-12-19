#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxupfi3i-jlyxyz====="
(
  set -e
  python 'dse_engine_cfg.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxupfi3i-jlyxyz exit=${code}====="
exit "$code"
