import time

from app.gateway import Gateway
from app.providers.base import Completion, Provider
from app.providers.timed import TimedProvider


class SlowProvider(Provider):
    """Pretends to be a real LLM: takes about 40 ms to answer."""
    name = "slow"

    def complete(self, prompt, model, max_tokens=256):
        time.sleep(0.04)
        return Completion("a slow answer", model, len(prompt.split()), 3)


timed = TimedProvider(SlowProvider())
gw = Gateway(timed)                      # Gateway can't tell it's wrapped
for q in ["one", "two", "three"]:
    gw.chat("acme", q)

print("provider name:", timed.name)
print("timings (ms):", [round(t, 1) for t in timed.timings_ms])
print("usage:", dict(gw.usage))