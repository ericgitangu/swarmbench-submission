#!/bin/bash
set -euo pipefail

mkdir -p /logs/verifier

# Install Gemini SDK for LLM judge (falls back to deterministic if GEMINI_API_KEY unset)
pip install -q google-genai 2>/dev/null || true

# Default to 0 reward if agent produced no output
if [ ! -f /logs/agent/output.json ]; then
    echo '{"reward": 0.0, "details": {"summary": "Agent produced no output at /logs/agent/output.json"}}' \
        > /logs/verifier/reward.json
    echo "0.0" > /logs/verifier/reward.txt
    echo "WARN: no agent output found"
    exit 0
fi

python3 /tests/judge.py \
    --agent-output /logs/agent/output.json \
    --oracle /tests/oracle.json \
    --reward-out /logs/verifier/reward.json

# Harbor reads reward.txt (float) — extract from reward.json
python3 -c "
import json, sys
try:
    r = json.load(open('/logs/verifier/reward.json'))
    reward = r['reward']
except Exception as e:
    print(f'Failed to read reward.json: {e}', file=sys.stderr)
    reward = 0.0
with open('/logs/verifier/reward.txt', 'w') as f:
    f.write(str(reward))
print(f'Final reward: {reward}')
"
