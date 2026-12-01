#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4pz689-a5s76l====="
(
  set -e
  node 'test_stress.js'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4pz689-a5s76l exit=${code}====="
exit "$code"
