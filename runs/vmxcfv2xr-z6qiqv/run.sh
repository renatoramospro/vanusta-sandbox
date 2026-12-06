#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcfv2xr-z6qiqv====="
(
  set -e
  python 'sbom_pipeline.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcfv2xr-z6qiqv exit=${code}====="
exit "$code"
