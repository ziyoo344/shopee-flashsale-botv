# -*- coding: utf-8 -*-

import requests
import json
from fake_useragent import UserAgent

class ShopeeAuth:
    def __init__(self, cookie_string):
        self.cookie_string = cookie_string
        self.session = requests.Session()
        self.ua = UserAgent()
        self._parse_cookies()
        
    def _parse_cookies(self):
        cookies = {}
        for item in self.cookie_string.split(';'):
            if '=' in item:
                key, val = item.strip().split('=', 1)
                cookies[key] = val
        self.session.cookies.update(cookies)
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'application/json',
            'Accept-Language': 'id-ID,id;q=0.9',
            'Referer': 'https://shopee.co.id/'
        })
        
    def validate_session(self):
        try:
            resp = self.session.get('https://shopee.co.id/api/v4/account/get_profile')
            return resp.status_code == 200
        except:
            return False
            
    def get_session(self):
        return self.session