#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxro89km-2lb2fb====="
(
  set -e
  python 'liveness_fixed.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxro89km-2lb2fb exit=${code}====="
exit "$code"
