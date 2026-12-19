#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxupytp2-k1h05r====="
(
  set -e
  python 'dse_engine_cfg.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxupytp2-k1h05r exit=${code}====="
exit "$code"
