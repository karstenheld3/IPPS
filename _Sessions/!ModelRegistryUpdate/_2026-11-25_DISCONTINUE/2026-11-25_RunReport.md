# Run Report: OpenAI Model Discontinuation 2026-12-11

**Run**: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-25_DISCONTINUE`
**Date**: 2026-11-25
**Mode**: DISCONTINUE
**Source notice**: API access ends 2026-12-11 for GPT-5, GPT-5 mini, GPT-5 nano, GPT-5 pro, o3, o3-pro.
**SOP**: Scenario 5 "Model Discontinuation (Keep, Disable)"

## Baseline (before changes)

| model_id | name | status | enabled | inventory_note |
|---|---|---|---|---|
| gpt-5 | GPT-5 | available | true | - |
| gpt-5-mini | GPT-5 Mini | available | true | - |
| gpt-5-nano | GPT-5 Nano | available | true | - |
| gpt-5-pro | GPT-5 Pro | untested | false | - |
| o3 | O3 | untested | false | - |
| o3-pro | O3 Pro | untested | false | - |

## Target state

All six models set to:
- `status: "deprecated"`
- `enabled: false`
- `inventory_note: "Deprecated 2026-11-25 (retires 2026-12-11)"`

## Decisions log

