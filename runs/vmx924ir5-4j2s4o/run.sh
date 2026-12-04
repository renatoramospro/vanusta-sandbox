#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx924ir5-4j2s4o====="
(
  set -e
  python 'cache_experiment.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx924ir5-4j2s4o exit=${code}====="
exit "$code"
