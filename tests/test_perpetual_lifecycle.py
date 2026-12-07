import json
import unittest
from unittest.mock import patch
import crypto_float as m
from markets import Instrument

class PerpetualLifecycle(unittest.TestCase):
    def test_perpetual_ticker_lifecycle_and_route(self):
        item=Instrument("binance","perpetual","BTCUSDT","BTC","USDT","crypto","TRADING","PERPETUAL")
        adapter=m.register_instrument(item)
        quotes=[]; states=[]; events=[]
        worker=m.MarketWorker(adapter,["BTC"],lambda *args:quotes.append(args),states.append)
        self.assertEqual(adapter.key,m.BTC_PERPETUAL_ROUTE)
        self.assertNotEqual(adapter.key,m.EXCHANGES["binance"].key)
        class Socket:
            def __init__(self,url,**c):
                self.callbacks=c
                self.url=url
            def run_forever(self,**opts):
                assert "/market/stream?streams=btcusdt@ticker" in self.url
                assert opts["sslopt"]["check_hostname"] is True
                self.callbacks["on_open"](self)
                assert "live" not in states
                self.callbacks["on_message"](self,json.dumps({"data":{"e":"24hrTicker","s":"BTCUSDT","c":"123","P":"1"}}))
                self.callbacks["on_close"](self,1000,None)
        with patch.object(m.websocket,"WebSocketApp",Socket), patch.object(m,"websocket_proxy_options",return_value={}),patch.object(m.trace,"event",wraps=m.trace.event) as log:
            self.assertTrue(worker._try_ws(["BTC"]))
            events=[call.args[0] for call in log.call_args_list]
        self.assertEqual(quotes[0][:2],("BTC","123"))
        self.assertIn("live",states)
        self.assertIn("handshake_success",events)
        self.assertIn("ticker_parsed",events)
        self.assertIn("connection_closed",events)

    def test_rest_status_never_reports_live(self):
        item=Instrument("binance","perpetual","BTCUSDT","BTC","USDT","crypto","TRADING","PERPETUAL")
        states=[]; quotes=[]
        worker=m.MarketWorker(m.register_instrument(item),["BTC"],lambda *a:quotes.append(a),states.append)
        with patch.object(worker.exchange,"rest_ticker",return_value=("123","1")):
            result=worker._rest_quote("BTC")
            worker._publish_rest(["BTC"],[result],0)
        self.assertEqual(states,["rest"])
        self.assertEqual(quotes[0][:2],("BTC","123"))
