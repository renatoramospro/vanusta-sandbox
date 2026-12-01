#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4wy47s-mp1emd====="
(
  set -e
  python 'data_transformer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4wy47s-mp1emd exit=${code}====="
exit "$code"
