import os
import unittest
from unittest.mock import patch
import crypto_float as m
from websocket._url import get_proxy_info

URL="wss://fstream.binance.com/market/stream?streams=btcusdt@ticker"
HOST="fstream.binance.com"
PROXY={"https":"http://proxy.example:8080"}

class FuturesWSProxy(unittest.TestCase):
    def route(self, rules, proxies=PROXY, env=None, url=URL):
        with patch.dict(os.environ,env or {},clear=True), patch.object(m.urllib.request,"getproxies",return_value=proxies), patch.object(m,"static_rules",return_value=rules), patch("proxy_route.socket.gethostbyname",return_value="192.0.2.5"), patch("proxy_route.socket.getfqdn",side_effect=lambda host:host):
            options=m.websocket_proxy_options(url)
            selected, _, _=get_proxy_info(HOST,True,options.get("http_proxy_host"),options.get("http_proxy_port",0))
        return selected, options

    def test_empty_rule_uses_configured_http_connect_proxy(self):
        selected, options=self.route(";")
        self.assertEqual(selected,"proxy.example")
        self.assertEqual(options,dict(proxy_type="http",http_proxy_host="proxy.example",http_proxy_port=8080))

    def test_valid_bypass_after_empty_is_preserved(self):
        self.assertEqual(self.route(";*.binance.com"),(None,{}))

    def test_proxy_disabled(self):
        self.assertEqual(self.route("",{}),(None,{}))

    def test_environment_no_proxy(self):
        env={"HTTPS_PROXY":PROXY["https"],"NO_PROXY":"fstream.binance.com"}
        self.assertEqual(self.route(";",{**PROXY,"no":"fstream.binance.com"},env),(None,{}))

    def test_spot_keeps_original_bypass(self):
        with patch.object(m.urllib.request,"proxy_bypass",return_value=True) as bypass:
            self.assertEqual(self.route(";",url="wss://data-stream.binance.vision/stream"),(None,{}))
        bypass.assert_called_once_with("data-stream.binance.vision")

    def test_gui_event_keeps_source(self):
        from types import SimpleNamespace
        row=SimpleNamespace(last_update=0)
        window=SimpleNamespace(rows={"key":row},_row_key=lambda *_:"key",
                               _on_ticker=lambda *_:setattr(row,"last_update",1))
        with patch.object(m.trace,"event") as event:
            m.CryptoFloat._apply_perpetual_quote(window,m.BTC_PERPETUAL_ROUTE,"BTC","123","0","0","WS",{})
        self.assertEqual(row.quote_source,"WS")
        self.assertEqual(event.call_args.args[0],"gui_quote_applied")
        self.assertEqual(event.call_args.kwargs["source"],"WS")
