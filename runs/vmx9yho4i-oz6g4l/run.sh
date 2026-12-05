#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx9yho4i-oz6g4l====="
(
  set -e
  python 'benchmark.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx9yho4i-oz6g4l exit=${code}====="
exit "$code"
