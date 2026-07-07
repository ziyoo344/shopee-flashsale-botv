# -*- coding: utf-8 -*-

import requests
import re
import json
from fake_useragent import UserAgent

class StockChecker:
    def __init__(self, product_url):
        self.product_url = product_url
        self.product_id = self._extract_product_id()
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'application/json'
        })
        
    def _extract_product_id(self):
        match = re.search(r'product/(\d+)/', self.product_url)
        return match.group(1) if match else None
        
    def get_product_info(self):
        try:
            api_url = f'https://shopee.co.id/api/v4/product/get_product_detail'
            params = {'product_id': self.product_id}
            
            resp = self.session.get(api_url, params=params)
            data = resp.json()
            
            if data.get('error') == 0:
                product = data['data']['product']
                return {
                    'name': product.get('name', 'Unknown'),
                    'price': product.get('price', 0) // 100000,
                    'stock': product.get('stock', 0),
                    'flashsale_price': product.get('flash_sale_price', 0) // 100000,
                    'flashsale_stock': product.get('flash_sale_stock', 0)
                }
            return None
        except:
            return None
            
    def is_flashsale_active(self):
        info = self.get_product_info()
        if info:
            return info.get('flashsale_stock', 0) > 0
        return False