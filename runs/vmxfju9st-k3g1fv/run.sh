#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxfju9st-k3g1fv====="
(
  set -e
  python 'main.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxfju9st-k3g1fv exit=${code}====="
exit "$code"
