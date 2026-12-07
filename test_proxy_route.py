import unittest
from unittest.mock import patch
import urllib.request as web
from proxy_route import open_https

class ConnectionObserved(Exception): pass

class Routing(unittest.TestCase):
    def run_route(self, rules, proxies, env=None):
        events=[]
        request=web.Request("https://fapi.binance.com/fapi/v1/exchangeInfo")
        with patch("proxy_route.static_rules",return_value=rules), patch.object(web,"getproxies",return_value=proxies), patch.object(web,"getproxies_environment",return_value=env or {}), patch("proxy_route.socket.gethostbyname",return_value="192.0.2.5"), patch("proxy_route.socket.getfqdn",return_value="fapi.binance.com"), patch.object(web.HTTPSHandler,"do_open",side_effect=ConnectionObserved):
            with self.assertRaises(ConnectionObserved):
                open_https(request,1,lambda stage,**kw:events.append((stage,kw)))
        return dict(events)
    def test_empty(self):
        data=self.run_route(";",{"https":"http://proxy.example:8080"})
        self.assertEqual(data["proxy_decision"]["legacy_match"],"empty")
        self.assertEqual(data["connection_target"]["route"],"proxy")
    def test_explicit_after_empty(self):
        data=self.run_route(";fapi.binance.com",{"https":"http://proxy.example:8080"})
        self.assertEqual(data["proxy_decision"]["effective_match"],"hostname")
        self.assertEqual(data["connection_target"]["route"],"direct")
    def test_no_match(self):
        self.assertEqual(self.run_route("example.org",{"https":"http://proxy.example:8080"})["connection_target"]["route"],"proxy")
    def test_proxy_off(self):
        self.assertEqual(self.run_route("",{})["connection_target"]["route"],"direct")
    def test_no_proxy_env(self):
        proxies={"https":"http://proxy.example:8080","no":"fapi.binance.com"}
        with patch.object(web,"proxy_bypass",side_effect=lambda host:web.proxy_bypass_environment(host,proxies)):
            self.assertEqual(self.run_route(";",proxies,proxies)["connection_target"]["route"],"direct")

if __name__=="__main__":
    unittest.main(verbosity=2)

