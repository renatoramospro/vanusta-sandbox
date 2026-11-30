#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2t6boj-ocr02a====="
(
  set -e
  python 'cost_model_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2t6boj-ocr02a exit=${code}====="
exit "$code"
