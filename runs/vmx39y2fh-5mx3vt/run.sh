#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx39y2fh-5mx3vt====="
(
  set -e
  python 'dependency_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx39y2fh-5mx3vt exit=${code}====="
exit "$code"
