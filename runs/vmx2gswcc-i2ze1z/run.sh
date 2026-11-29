#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2gswcc-i2ze1z====="
(
  set -e
  python 'stream_processor_optimized.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2gswcc-i2ze1z exit=${code}====="
exit "$code"
