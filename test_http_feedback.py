import json, unittest, urllib.error
from unittest.mock import patch
import crypto_float as m

class Feedback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=m.QApplication.instance() or m.QApplication([])
    def test_failed_search_stops_timer_and_ignores_stale_signal(self):
        class Stub(m.QWidget):
            _catalog_completed=m.CryptoFloat._catalog_completed
            def _show_catalog(self, data, error): self.calls.append(error)
        w=Stub();w.calls=[];req={};w._catalog_request=req
        w._catalog_progress=m.QLabel(w);w._catalog_deadline=m.QTimer(w);w._catalog_deadline.start(22000)
        w._catalog_completed(req,[],'timeout')
        self.assertFalse(w._catalog_deadline.isActive())
        w._catalog_completed(req,[],'duplicate')
        self.assertEqual(w.calls,['timeout'])
    def test_kline_failure_keeps_retry_visible(self):
        ex=m.EXCHANGES['binance']
        with patch.object(m.urllib.request,'getproxies',return_value={}), patch.object(m.urllib.request,'proxy_bypass',return_value=False), patch.object(m.trace,'proxy_shape',return_value={}), patch.object(m.trace,'open_https',side_effect=urllib.error.URLError(TimeoutError())):
            w=m.KlineWindow(ex,'ETH')
            loop=m.QTimer();loop.setSingleShot(True);loop.timeout.connect(self.app.quit);loop.start(300)
            self.app.exec()
            self.assertIn('timeout',w.status.text())
            self.assertFalse(w._retry_kline.isHidden())
            req=w._request_id;w._refresh_klines();self.assertEqual(req,w._request_id)
            w.close()
if __name__=='__main__':unittest.main(verbosity=2)


