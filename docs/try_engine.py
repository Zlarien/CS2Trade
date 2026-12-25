"""One trade-up through the real engine, with made-up prices: no network, no Docker."""

import asyncio

from engine.tradeup import OwnedItem, compute_trade_up
from pricing.base import PriceQuote, PriceSource

# Example prices in EUR, not market prices.
PRICES = {"AUG | Eye of Zapems": 1.0, "AWP | Crakow!": 20.0, "Zeus x27 | Dragon Snore": 4.0}


class ExamplePrices(PriceSource):
    async def get_price(self, item_name: str) -> PriceQuote:
        return PriceQuote(item_name, PRICES[item_name.rsplit(" (", 1)[0]], "EUR", "example")


async def main() -> None:
    ten_skins = [OwnedItem("AUG | Eye of Zapems", 0.25)] * 10
    r = await compute_trade_up(ten_skins, [ExamplePrices()])
    for o in r.outcomes:
        print(f"{o.probability:.0%}  {o.skin_name} ({o.wear})  {o.price:.2f} EUR")
    print(f"expected {r.gross_expected_value:.2f} - fees {r.fees:.2f} "
          f"- your 10 skins {r.opportunity_cost:.2f} = net {r.net_expected_value:+.2f} EUR")


asyncio.run(main())
