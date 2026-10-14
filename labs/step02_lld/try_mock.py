from app.providers.base import Provider
from app.providers.mock import MockProvider

provider = MockProvider()
print(provider.complete("What is a gateway?", model="mock-small"))

class BrokenProvider(Provider):      # forgot to write complete()
    name = "broken"

try:
    BrokenProvider()
except TypeError as e:
    print("blocked:", e)