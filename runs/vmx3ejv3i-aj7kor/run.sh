#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3ejv3i-aj7kor====="
(
  set -e
  python 'lineage_tracker.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3ejv3i-aj7kor exit=${code}====="
exit "$code"
