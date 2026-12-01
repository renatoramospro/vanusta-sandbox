#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4g1kml-1x06xf====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4g1kml-1x06xf exit=${code}====="
exit "$code"
