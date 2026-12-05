# grok-fleet-advisor

A small Python tool that reads a fleet report (the JSON from [jamf-ios-fleet-tools](https://github.com/jonliles-dev/jamf-ios-fleet-tools), or the included sample) and asks the **Grok API** to write a plain-English **patch-readiness summary**: a one-line verdict plus a few bullets on OS status, app version gaps and the best next step.

I administer a large iOS fleet, and the useful question each month is "are we ready to push this iOS update?", not "here are 40 tables". This is a compact example of using Grok for that: structured data in, short human summary out.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env && set -a && source .env && set +a    # add your XAI_API_KEY

python -m advisor samples/sample_report.json               # calls the Grok API
python -m advisor samples/sample_report.json --show-prompt # prints the prompt, no API call
```

With real data:

```bash
python -m jamf_fleet report --target 18.2 --bundle-id com.example.app > fleet.json   # from jamf-ios-fleet-tools
python -m advisor fleet.json
```

The sample data in `samples/` is made up for demonstration.

## About the xAI API (verified 2026-12-05)

| Setting | Default | Env var |
|---|---|---|
| Base URL | `https://api.x.ai/v1` | `XAI_BASE_URL` |
| Model | `grok-4.7` (xAI's current flagship per its docs and pricing page on the date above) | `XAI_MODEL` |
| Endpoint style | Responses API (`POST /v1/responses`) | `XAI_API_STYLE=chat` switches to `POST /v1/chat/completions` |
| Key | none, required | `XAI_API_KEY` |

xAI's docs mark Chat Completions as deprecated in favor of the Responses API, so Responses is the default here. Both are OpenAI-compatible. Model names change over time; if a call fails with an unknown-model error, check the current list in the xAI docs and set `XAI_MODEL`.

## Privacy

The Jamf tool's report contains only counts and version numbers by default (no device names, serial numbers or users). Review `--show-prompt` output before sending anything from a managed environment to any external API, and follow your organization's data policies.

## Tests

The tests mock the HTTP layer; they never call the real API and need no key.

```bash
pytest -q
```

## License

MIT, see [LICENSE](LICENSE).
