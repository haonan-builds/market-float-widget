import json
import os
import unittest
from unittest.mock import patch
import crypto_float as m
from markets import Instrument

class BitgetQuote(unittest.TestCase):
    def setUp(self):
        self.adapter=m.register_instrument(Instrument("bitget","perpetual","MUUSDT","MU","USDT","rwa","normal","perpetual"))

    def test_native_classic_match_and_isolation(self):
        self.assertEqual(self.adapter.key,m.BITGET_MU_ROUTE)
        url, sub=self.adapter.ws_setup(["MU"])
        self.assertEqual(url,"wss://ws.bitget.com/v2/ws/public")
        arg=dict(instType="USDT-FUTURES",channel="ticker",instId="MUUSDT")
        self.assertEqual(sub,dict(op="subscribe",args=[arg]))
        msg=dict(arg=arg,data=[dict(symbol="MUUSDT",lastPr="123",change24h="0.01")])
        self.assertEqual(self.adapter.parse_ws(json.dumps(msg)),[("MU","123","1.0000","0")])
        msg["arg"]["instType"]="SPOT"
        self.assertEqual(self.adapter.parse_ws(json.dumps(msg)),[])
        msg["arg"]["instType"]="USDT-FUTURES"
        msg["data"][0]["symbol"]="BTCUSDT"
        self.assertEqual(self.adapter.parse_ws(json.dumps(msg)),[])
        self.assertNotEqual(self.adapter.key,m.EXCHANGES["bitget"].key)

    def test_business_code_and_native_symbol(self):
        for code,symbol,price,expected in [
            ("00000","MUUSDT","123",("123","0.0000")),
            ("40017","MUUSDT","123",None),
            ("00000","BTCUSDT","123",None),
            ("00000","MUUSDT","NaN",None),
        ]:
            with self.subTest(code=code,symbol=symbol,price=price), patch.object(m.trace,"read_json",return_value=dict(code=code,data=[dict(symbol=symbol,lastPr=price)])) as read:
                self.assertEqual(self.adapter.rest_ticker("MU"),expected)
                self.assertIn("productType=USDT-FUTURES&symbol=MUUSDT",read.call_args.args[0].full_url)

    def test_futures_static_proxy_and_explicit_bypass(self):
        url,_=self.adapter.ws_setup(["MU"])
        with patch.dict(os.environ,{},clear=True),patch.object(m.urllib.request,"getproxies",return_value={"https":"http://proxy.example:8080"}),patch("proxy_route.socket.gethostbyname",return_value="192.0.2.5"),patch("proxy_route.socket.getfqdn",side_effect=lambda host:host):
            with patch.object(m,"static_rules",return_value=";"):
                self.assertEqual(m.websocket_proxy_options(url,bitget_market=True)["http_proxy_host"],"proxy.example")
            with patch.object(m,"static_rules",return_value=";ws.bitget.com"):
                self.assertEqual(m.websocket_proxy_options(url,bitget_market=True),{})
            with patch.object(m.urllib.request,"proxy_bypass",return_value=True):
                self.assertEqual(m.websocket_proxy_options(url),{})
