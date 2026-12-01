#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx47pcuo-p7k0f1====="
(
  set -e
  python 'threat_model_generator_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx47pcuo-p7k0f1 exit=${code}====="
exit "$code"
