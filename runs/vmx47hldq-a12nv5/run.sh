#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx47hldq-a12nv5====="
(
  set -e
  python 'threat_model_generator_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx47hldq-a12nv5 exit=${code}====="
exit "$code"
