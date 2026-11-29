#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2e2gkt-hkwcmx====="
(
  set -e
  python 'fuzz_experiment_corrected.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2e2gkt-hkwcmx exit=${code}====="
exit "$code"
