#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx47bsuu-so1d71====="
(
  set -e
  python 'threat_model_generator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx47bsuu-so1d71 exit=${code}====="
exit "$code"
