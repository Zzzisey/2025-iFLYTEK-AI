# -*- coding:utf-8 -*-
import websocket
import hashlib
import hmac
import base64
import json
import ssl
from urllib.parse import urlparse, urlencode
from datetime import datetime
from time import mktime
from wsgiref.handlers import format_date_time

class SparkClient:
    def __init__(self, app_id, api_key, api_secret):
        self.app_id = app_id
        self.api_key = api_key
        self.api_secret = api_secret
        self.ws = None

    def _create_url(self, url):
        host = urlparse(url).netloc
        path = urlparse(url).path

        now = datetime.now()
        date = format_date_time(mktime(now.timetuple()))

        signature_origin = f"host: {host}\n"
        signature_origin += f"date: {date}\n"
        signature_origin += f"GET {path} HTTP/1.1"

        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()

        signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')

        authorization_origin = (
            f'api_key="{self.api_key}", '
            f'algorithm="hmac-sha256", '
            f'headers="host date request-line", '
            f'signature="{signature_sha_base64}"'
        )

        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')

        v = {
            "authorization": authorization,
            "date": date,
            "host": host
        }
        return url + '?' + urlencode(v)

    def _on_error(self, ws, error):
        print("### SparkClient error:", error)

    def _on_close(self, ws, *args):
        print("### SparkClient closed ###")

    def run(self, url, on_open_callback, on_message_callback, on_error_callback=None, on_close_callback=None):
        ws_url = self._create_url(url)
        self.ws = websocket.WebSocketApp(
            ws_url,
            on_message=on_message_callback,
            on_error=on_error_callback if on_error_callback else self._on_error,
            on_close=on_close_callback if on_close_callback else self._on_close
        )
        self.ws.on_open = on_open_callback
        self.ws.run_forever(sslopt={"cert_reqs": ssl.CERT_NONE})
