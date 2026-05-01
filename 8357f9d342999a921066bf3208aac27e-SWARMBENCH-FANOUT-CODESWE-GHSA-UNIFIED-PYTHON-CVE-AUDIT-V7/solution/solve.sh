#!/bin/bash

# Copyright (c) 2026 Eric Gitangu <developer.ericgitangu@gmail.com>
# SPDX-License-Identifier: MIT

set -euo pipefail
# Oracle solution: copy the known correct answer to the agent output location.
# Harbor volume-mounts /logs/agent/ so this file appears on host automatically.
mkdir -p /logs/agent
cp /solution/oracle.json /logs/agent/output.json
echo "Oracle solution applied."
