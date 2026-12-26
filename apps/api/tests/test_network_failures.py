"""Un service extérieur qui ne répond pas du tout ne doit jamais donner une erreur 500."""

import httpx
import pytest

from auth.openid import OpenIDVerificationError, verify_openid_callback
from engine.valuation import value_market_hash_name
from pricing.skinport import SkinportPriceSource
from pricing.steam_market import SteamMarketPriceSource
from steam.public import SteamProfileError, fetch_inventory, resolve_steam_id64

ITEM = "AK-47 | Redline (Field-Tested)"


@pytest.fixture(params=[httpx.ConnectError, httpx.ReadTimeout])
def dead_client(request) -> httpx.AsyncClient:
    def handler(req: httpx.Request) -> httpx.Response:
        raise request.param("aucune réponse", request=req)

    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def _steam_ok(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"success": True, "median_price": "12,10€", "volume": "900"})


@pytest.mark.asyncio
async def test_steam_takes_over_when_skinport_is_unreachable(dead_client) -> None:
    steam_client = httpx.AsyncClient(transport=httpx.MockTransport(_steam_ok))
    sources = [SkinportPriceSource(dead_client), SteamMarketPriceSource(steam_client)]

    valuation = await value_market_hash_name(ITEM, sources)

    assert valuation is not None
    assert (valuation.price, valuation.source) == (12.1, "steam_market")


@pytest.mark.asyncio
async def test_no_price_when_no_source_answers(dead_client) -> None:
    sources = [SkinportPriceSource(dead_client), SteamMarketPriceSource(dead_client)]

    assert await value_market_hash_name(ITEM, sources) is None


@pytest.mark.asyncio
async def test_inventory_and_profile_raise_a_clean_error(dead_client) -> None:
    with pytest.raises(SteamProfileError, match="ne répond pas"):
        await fetch_inventory("76561198034202275", dead_client)
    with pytest.raises(SteamProfileError, match="ne répond pas"):
        await resolve_steam_id64("un-pseudo", dead_client, "cle-de-test")


@pytest.mark.asyncio
async def test_sign_in_raises_a_clean_error(dead_client) -> None:
    with pytest.raises(OpenIDVerificationError, match="ne répond pas"):
        await verify_openid_callback({"openid.mode": "id_res"}, dead_client)
