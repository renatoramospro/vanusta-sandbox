#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx57zaxx-6flzu5====="
(
  set -e
  python 'workflow_orchestrator.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx57zaxx-6flzu5 exit=${code}====="
exit "$code"
