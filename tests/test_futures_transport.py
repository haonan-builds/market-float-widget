import unittest
from unittest.mock import patch
import crypto_float as m

class FuturesFallback(unittest.TestCase):
    def test_worker_futures_ticker_uses_corrected_transport_without_gui_context(self):
        self.assertIsNone(getattr(m.trace.state, "context", None))
        with patch.object(m.trace, "read_json", return_value={"lastPrice":"123","priceChangePercent":"1"}) as read:
            result=m.http_get_json("https://fapi.binance.com/fapi/v1/ticker/24hr?symbol=BTCUSDT",timeout=6)
        self.assertEqual(result["lastPrice"],"123")
        self.assertEqual(read.call_args.args[0].full_url,"https://fapi.binance.com/fapi/v1/ticker/24hr?symbol=BTCUSDT")
        self.assertEqual(read.call_args.args[1],6)

    def test_spot_fallback_keeps_existing_transport(self):
        with patch.object(m.urllib.request,"urlopen") as open_url, patch.object(m.trace,"read_json") as corrected:
            open_url.return_value.__enter__.return_value.read.return_value=b'{"lastPrice":"99"}'
            self.assertEqual(m.BinanceExchange().rest_ticker("BTC"),("99","0"))
        corrected.assert_not_called()
        self.assertIn("api.binance.com",open_url.call_args.args[0].full_url)
