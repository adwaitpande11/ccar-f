# Adding a provider

The harness only depends on `evals.providers.base.Provider`. Adding a backend
means writing one adapter and registering it — no changes to the runner,
scoring, or reporting.

## 1. Implement the protocol

Create `evals/providers/<name>.py`:

```python
from evals.providers.base import Completion


class MyProvider:
    name = "myprovider"

    def __init__(self, api_key: str | None = None) -> None:
        # Read the key from the environment; never hardcode it.
        ...

    def complete(
        self,
        *,
        model: str,
        system: str | None,
        user: str,
        max_tokens: int,
    ) -> Completion:
        response = ...  # call your SDK here

        return Completion(
            text=response.text,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            model=model,
            stop_reason=response.stop_reason,  # must be "max_tokens" when truncated
        )
```

Two rules matter:

- **`system=None` must mean "no system prompt".** The baseline variant relies
  on this to measure the model's true default behaviour.
- **`stop_reason` must be `"max_tokens"` when the response was cut off.**
  Truncated responses are excluded from scoring; if you report `None` instead,
  a truncated answer will be scored as if it were concise.

## 2. Register it

In `evals/providers/registry.py`:

```python
def _myprovider() -> Provider:
    from evals.providers.myprovider import MyProvider

    return MyProvider()


_FACTORIES = {
    "anthropic": _anthropic,
    "myprovider": _myprovider,
}
```

## 3. Add pricing

Add an entry to `evals/pricing.yaml` so `--dry-run` can estimate cost:

```yaml
models:
  my-model-name:
    input_per_mtok: 0.50
    output_per_mtok: 1.50
```

## 4. Verify

```bash
python -m evals.runner --provider myprovider --model my-model-name --dry-run
python -m evals.runner --provider myprovider --model my-model-name --limit 1
```

The `--limit 1` run costs a handful of calls and exercises every phase:
generation, claim extraction, coverage, and readability.
