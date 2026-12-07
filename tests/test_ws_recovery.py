import os,threading,time,unittest,json
from unittest.mock import patch
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import crypto_float as m
from markets import Instrument

class RecoveryTests(unittest.TestCase):
    def worker(self):
        return m.MarketWorker(m.BinanceExchange(),['BTC'],lambda *a:None,lambda *a:None)

    def test_ws_retry_occurs_while_https_rest_is_blocked(self):
        w=self.worker();w.RETRY_SECONDS=.02
        entered=threading.Event();release=threading.Event();retried=threading.Event();calls=[]
        def rest(symbol):entered.set();release.wait(5);return ('90','0')
        def ws(symbols):
            calls.append(time.monotonic())
            if len(calls)>1:
                if entered.wait(2) and not release.is_set():retried.set()
                w.stop()
            return False
        with patch.object(w.exchange,'rest_ticker',side_effect=rest),patch.object(w,'_try_ws',side_effect=ws):
            w.start()
            try:self.assertTrue(retried.wait(2),'WS retry waited for blocking REST')
            finally:release.set();w.stop();w.join(3)
        self.assertFalse(w.is_alive())

    def blocked_poll(self,w,result=('90','0')):
        entered=threading.Event();release=threading.Event()
        def rest(symbol):entered.set();release.wait(5);return result
        p=patch.object(w.exchange,'rest_ticker',side_effect=rest);p.start();self.addCleanup(p.stop)
        w.mode='rest';t=threading.Thread(target=w._poll_rest,args=(['BTC'],));t.start()
        self.assertTrue(entered.wait(2));self.addCleanup(lambda:(release.set(),w.stop(),t.join(3)))
        return release,t

    def test_late_rest_cannot_overwrite_resumed_ws_quote(self):
        w=self.worker();quotes=[];states=[];w.on_ticker=lambda *a:quotes.append(a);w.on_status=states.append
        release,t=self.blocked_poll(w)
        with w._lock:
            w._connected=True;w.mode='ws';w.on_ticker('BTC','100','0','0')
        release.set();t.join(2)
        self.assertEqual([q[1] for q in quotes],['100']);self.assertNotIn('rest',states)

    def test_inflight_old_subscription_rest_result_is_discarded(self):
        w=self.worker();quotes=[];w.on_ticker=lambda *a:quotes.append(a)
        release,t=self.blocked_poll(w);w.update_symbols(['ETH']);release.set();t.join(2)
        self.assertEqual(quotes,[]);self.assertEqual(w._pending,['ETH'])

    def test_stopped_worker_does_not_publish_inflight_rest(self):
        w=self.worker();quotes=[];w.on_ticker=lambda *a:quotes.append(a)
        release,t=self.blocked_poll(w);w.stop();release.set();t.join(2)
        self.assertEqual(quotes,[])

    def test_failure_on_one_route_does_not_block_another_route(self):
        blocked=self.worker();release,t=self.blocked_poll(blocked)
        other=self.worker();other.RETRY_SECONDS=.01;done=threading.Event()
        def ws(symbols):done.set();other.stop();return True
        with patch.object(other,'_try_ws',side_effect=ws):
            other.start()
            try:self.assertTrue(done.wait(2));self.assertTrue(t.is_alive())
            finally:other.stop();other.join(3);release.set();blocked.stop();t.join(3)

    def test_bitget_native_subscription_repeated_and_handshake_is_not_live(self):
        item=Instrument('bitget','perpetual','BTCUSDT','BTC','USDT','crypto','normal','perpetual')
        adapter=m.register_instrument(item);states=[];quotes=[];sent=[]
        w=m.MarketWorker(adapter,['BTC'],lambda *a:quotes.append(a),states.append)
        class Socket:
            def __init__(self,url,**callbacks):self.c=callbacks
            def send(self,data):sent.append(json.loads(data))
            def close(self):pass
            def run_forever(self,**opts):
                self_outer.assertEqual(opts['sslopt'],{'cert_reqs':m.ssl.CERT_REQUIRED,'check_hostname':True})
                self.c['on_open'](self)
                self_outer.assertFalse(w._connected)
                self.c['on_message'](self,json.dumps({'event':'subscribe','arg':{'channel':'ticker','instType':'USDT-FUTURES','instId':'BTCUSDT'}}))
                self_outer.assertFalse(w._connected)
                self.c['on_message'](self,json.dumps({'arg':{'channel':'ticker','instId':'BTCUSDT'},'data':[{'instId':'BTCUSDT','lastPr':'100','change24h':'0'}]}))
                self_outer.assertTrue(w._connected)
                self.c['on_close'](self,1000,'test close')
        self_outer=self
        with patch.object(m.websocket,'WebSocketApp',Socket):
            self.assertTrue(w._try_ws(['BTC']));self.assertTrue(w._try_ws(['BTC']))
        self.assertEqual(len(quotes),2);self.assertEqual(sent[0],sent[1]);self.assertEqual(sent[0]['args'][0]['instType'],'USDT-FUTURES')
        self.assertEqual(sent[0]['args'][0]['instId'],'BTCUSDT');self.assertFalse(w._connected)

    def test_old_socket_packet_after_symbol_change_is_ignored(self):
        w=self.worker();quotes=[];w.on_ticker=lambda *a:quotes.append(a)
        class Socket:
            def __init__(self,url,**callbacks):self.c=callbacks
            def close(self):pass
            def run_forever(self,**opts):
                self.c['on_open'](self);w.update_symbols(['ETH'])
                self.c['on_message'](self,json.dumps({'e':'24hrTicker','s':'BTCUSDT','c':'100','P':'0','p':'0'}))
        with patch.object(m.websocket,'WebSocketApp',Socket):w._try_ws(['BTC'])
        self.assertEqual(quotes,[]);self.assertNotEqual(w.symbols,['ETH']) # only supervisor consumes pending

    def test_old_watchdog_cannot_close_replacement_socket(self):
        w=self.worker()
        class S:
            closed=False
            def close(self):self.closed=True
        old,new=S(),S();w._ws=new;w._opened=False;w._abort_pending(old)
        self.assertFalse(old.closed);self.assertFalse(new.closed)

if __name__=='__main__':unittest.main()
