#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxq6n8vs-rz4i7e====="
(
  set -e
  python 'benchmark_stall.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxq6n8vs-rz4i7e exit=${code}====="
exit "$code"
