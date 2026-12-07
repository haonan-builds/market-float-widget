import json
import unittest
from unittest.mock import patch
import crypto_float as app
from markets import Instrument

class BitgetSpot(unittest.TestCase):
    def setUp(self):
        self.spot = app.register_instrument(Instrument("bitget","spot","SOLUSDT","SOL","USDT","spot","online"))
        self.future = app.register_instrument(Instrument("bitget","perpetual","SOLUSDT","SOL","USDT","crypto","normal","perpetual"))

    def test_spot_subscription_and_identity(self):
        self.assertNotEqual(self.spot.key, self.future.key)
        self.assertTrue(app.quote_diagnostics_enabled(self.spot.key))
        url, sub = self.spot.ws_setup(["SOL"])
        self.assertEqual(url,"wss://ws.bitget.com/v2/ws/public")
        self.assertEqual(sub["args"],[{"instType":"SPOT","channel":"ticker","instId":"SOLUSDT"}])
        packet = dict(arg=sub["args"][0],data=[dict(instId="SOLUSDT",lastPr="121",change24h="0.01")],ts=1700000000000)
        self.assertEqual(self.spot.parse_ws(json.dumps(packet)),[("SOL","121","1.0000","0")])
        self.assertEqual(self.future.parse_ws(json.dumps(packet)),[])
        packet["arg"]["instType"]="USDT-FUTURES"
        self.assertEqual(self.spot.parse_ws(json.dumps(packet)),[])
        packet["arg"]["instType"]="SPOT"
        packet["arg"]["instId"]="BTCUSDT"
        self.assertEqual(self.spot.parse_ws(json.dumps(packet)),[])

    def test_spot_rest_proxy_path_and_native_symbol(self):
        rows = [dict(symbol="BTCUSDT",lastPr="100"),dict(symbol="SOLUSDT",lastPr="NaN"),dict(symbol="SOLUSDT",lastPr="42.7")]
        with patch.object(app.trace,"read_json",return_value=dict(code="00000",data=rows)) as read:
            self.assertEqual(self.spot.rest_ticker("SOL"),("42.7","0.0000"))
            self.assertEqual(read.call_args.args[0].full_url,"https://api.bitget.com/api/v2/spot/market/tickers?symbol=SOLUSDT")
            read.return_value=dict(code="00000",data=rows[:2])
            self.assertIsNone(self.spot.rest_ticker("SOL"))
            read.return_value=dict(code="40017",data=rows)
            self.assertIsNone(self.spot.rest_ticker("SOL"))
