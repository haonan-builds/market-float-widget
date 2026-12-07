import json
import unittest
from unittest.mock import patch

import crypto_float as app
from markets import Instrument


class OkxSpotQuote(unittest.TestCase):
    def test_static_proxy_ignores_empty_override_but_preserves_real_bypass(self):
        url = "wss://ws.okx.com/ws/v5/public"
        with patch.object(app.urllib.request, "getproxies", return_value={"https": "http://proxy.test:8080"}), patch.object(app.urllib.request, "getproxies_environment", return_value={}):
            with patch.object(app, "static_rules", return_value=";"):
                self.assertEqual(app.websocket_proxy_options(url, okx_market=True)["http_proxy_port"], 8080)
            with patch.object(app, "static_rules", return_value=";ws.okx.com"):
                self.assertEqual(app.websocket_proxy_options(url, okx_market=True), {})

    def test_environment_bypass_takes_precedence(self):
        url = "wss://ws.okx.com/ws/v5/public"
        with patch.object(app.urllib.request, "getproxies", return_value={"https": "http://proxy.test:8080"}), patch.object(app.urllib.request, "getproxies_environment", return_value={"no": "ws.okx.com"}), patch.object(app.urllib.request, "proxy_bypass", return_value=True), patch.object(app, "static_rules") as static:
            self.assertEqual(app.websocket_proxy_options(url, okx_market=True), {})
            static.assert_not_called()

    def test_native_ws_and_rest_quote_paths(self):
        spot = app.register_instrument(Instrument("okx", "spot", "ETH-USDT", "ETH", "USDT", "spot", "live"))
        url, sub = spot.ws_candidates(["ETH"])[0]
        self.assertEqual(url, "wss://ws.okx.com/ws/v5/public")
        self.assertEqual(sub["args"], [{"channel": "tickers", "instId": "ETH-USDT"}])
        ticker = {"instId": "ETH-USDT", "last": "100", "open24h": "80"}
        self.assertEqual(spot.parse_ws(json.dumps({"arg": sub["args"][0], "data": [ticker]}))[0][:3], ("ETH", "100", "25.0000"))
        with patch.object(app.trace, "read_json", return_value={"code": "0", "data": [ticker]}) as read:
            self.assertEqual(spot.rest_ticker("ETH"), ("100", "25.0000"))
            self.assertEqual(read.call_args.args[0].full_url, "https://www.okx.com/api/v5/market/ticker?instId=ETH-USDT")
            read.return_value = {"code": "51001", "data": [ticker]}
            self.assertIsNone(spot.rest_ticker("ETH"))
