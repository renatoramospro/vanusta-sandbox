#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcg2mmq-w0k1aj====="
(
  set -e
  python 'sbom_pipeline.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcg2mmq-w0k1aj exit=${code}====="
exit "$code"
