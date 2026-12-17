import unittest
from unittest.mock import patch
import crypto_float as app
from markets import Instrument

class BitgetCandles(unittest.TestCase):
    def test_spot_and_futures_validate_business_status(self):
        for market in ("spot", "perpetual"):
            item=Instrument("bitget", market, "BTCUSDT", "BTC", "USDT", "crypto", "live")
            adapter=app.register_instrument(item)
            with patch.object(app,"http_get_json",return_value={"code":"40017","data":[["2","1","1","1","1"]]}):
                with self.assertRaisesRegex(ValueError,"40017"):
                    adapter.fetch_klines("BTC","15m")
            with patch.object(app,"http_get_json",return_value={"code":"00000","data":[]}):
                with self.assertRaisesRegex(ValueError,"no candle"):
                    adapter.fetch_klines("BTC","1m")
