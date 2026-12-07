import json
import unittest
from unittest.mock import patch

import crypto_float as app
from markets import Instrument


class BetaScope(unittest.TestCase):
    def test_okx_swap_restores_and_routes_with_no_feature_flag(self):
        spot = Instrument("okx", "spot", "BTC-USDT", "BTC", "USDT", "spot", "live")
        swap = Instrument("okx", "perpetual", "BTC-USDT-SWAP", "BTC", "USDT", "crypto", "live")
        a = app.register_instrument(spot)
        b = app.register_instrument(swap)
        self.assertNotEqual(a.key, b.key)
        self.assertEqual(app.restore_instrument(swap.to_dict())["exchange"], b.key)
        self.assertEqual(app.export_instrument({"exchange": b.key})["instrument_id"], "BTC-USDT-SWAP")
        url, sub = b.ws_setup(["BTC"])
        self.assertEqual(url, "wss://ws.okx.com/ws/v5/public")
        self.assertEqual(sub["args"], [{"channel": "tickers", "instId": "BTC-USDT-SWAP"}])
        packet = json.dumps({"arg": sub["args"][0], "data":[{"instId":"BTC-USDT-SWAP","last":"100","open24h":"80"}]})
        self.assertEqual(b.parse_ws(packet)[0][:2], ("BTC", "100"))
        self.assertEqual(a.parse_ws(packet)[0][0], "")
        with patch.object(app, "http_get_json", return_value={"code":"0","data":[{"last":"100","open24h":"80"}]}) as req:
            self.assertEqual(b.rest_ticker("BTC"), ("100","25.0000"))
            self.assertIn("instId=BTC-USDT-SWAP", req.call_args.args[0])
        with patch.object(app, "http_get_json", return_value={"code":"0","data":[["1","1","1","1","1"]]}) as req:
            self.assertEqual(len(b.fetch_klines("BTC","15m")),1)
            self.assertIn("instId=BTC-USDT-SWAP&bar=15m",req.call_args.args[0])

    def test_okx_spot_remains_available(self):
        spot = Instrument("okx", "spot", "BTC-USDT", "BTC", "USDT", "spot", "live")
        self.assertEqual(app.register_instrument(spot).pair("BTC"), "BTC-USDT")
