#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjotfyh-rknmqx====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjotfyh-rknmqx exit=${code}====="
exit "$code"
