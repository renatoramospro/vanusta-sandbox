#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq67tlw-yye0rm====="
(
  set -e
  python 'pipeline_sim.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq67tlw-yye0rm exit=${code}====="
exit "$code"
