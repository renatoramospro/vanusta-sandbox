#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxphw0i8-blxf5d====="
(
  set -e
  python 'jit_benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxphw0i8-blxf5d exit=${code}====="
exit "$code"
