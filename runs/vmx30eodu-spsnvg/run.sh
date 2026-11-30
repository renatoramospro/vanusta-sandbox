#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx30eodu-spsnvg====="
(
  set -e
  python 'latency_simulator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx30eodu-spsnvg exit=${code}====="
exit "$code"
