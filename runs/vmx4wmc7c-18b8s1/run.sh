#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4wmc7c-18b8s1====="
(
  set -e
  python 'propagation_flow.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4wmc7c-18b8s1 exit=${code}====="
exit "$code"
