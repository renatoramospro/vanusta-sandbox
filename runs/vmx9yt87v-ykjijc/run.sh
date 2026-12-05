#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9yt87v-ykjijc====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9yt87v-ykjijc exit=${code}====="
exit "$code"
