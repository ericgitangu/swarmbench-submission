#!/bin/bash
# Gold solution: copy oracle answer to agent output location
set -euo pipefail
mkdir -p /logs/agent
cp /solution/oracle.json /logs/agent/output.json
echo "Oracle solution applied — reward should be 1.0"
