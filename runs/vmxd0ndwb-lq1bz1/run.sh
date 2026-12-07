#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd0ndwb-lq1bz1====="
(
  set -e
  python 'conformidade_simulacao.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd0ndwb-lq1bz1 exit=${code}====="
exit "$code"
