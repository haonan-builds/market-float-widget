import unittest
from unittest.mock import patch
import urllib.request
import proxy_route as route
import request_trace as trace

class ProxyPerformance(unittest.TestCase):
    def test_empty_override_performs_no_resolver_calls(self):
        with patch.object(route.socket,"gethostbyname") as ip, patch.object(route.socket,"getfqdn") as fqdn:
            self.assertEqual(route.match_rules("api.bitget.com","; ;"),("empty",None))
            ip.assert_not_called()
            fqdn.assert_not_called()

    def test_rule_change_still_uses_resolved_aliases(self):
        with patch.object(route.socket,"gethostbyname",return_value="192.0.2.9"), patch.object(route.socket,"getfqdn",return_value="example.test"):
            self.assertEqual(route.match_rules("api.bitget.com",";"),("empty",None))
            self.assertEqual(route.match_rules("api.bitget.com",";192.0.2.9"),("empty","ipv4"))
            self.assertEqual(route.match_rules("api.bitget.com",";example.test"),("empty","canonical"))

    def test_logging_does_not_call_windows_bypass(self):
        ctx=trace.begin("kline")
        with trace.bind(ctx), patch.object(trace.urllib.request,"proxy_bypass",side_effect=AssertionError("unexpected bypass lookup")), patch.object(trace,"open_https",side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                trace.read_json(urllib.request.Request("https://api.bitget.com"),8)
