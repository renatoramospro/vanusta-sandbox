#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2h4i2i-h06l6j====="
(
  set -e
  python 'stream_processor_final_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2h4i2i-h06l6j exit=${code}====="
exit "$code"
