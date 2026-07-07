# -*- coding: utf-8 -*-

import requests
import json
import re

class FlashsaleBot:
    def __init__(self, auth):
        self.session = auth.get_session()
        self.base_url = 'https://shopee.co.id'
        
    def checkout(self, address_id, payment_method):
        try:
            # Step 1: Get checkout page
            checkout_url = f'{self.base_url}/api/v4/cart/checkout'
            payload = {
                'address_id': address_id,
                'payment_method': payment_method,
                'shopee_pay': payment_method == 'ShopeePay'
            }
            
            resp = self.session.post(checkout_url, json=payload)
            data = resp.json()
            
            if data.get('error') == 0:
                # Step 2: Place order
                order_url = f'{self.base_url}/api/v4/order/place_order'
                order_payload = {
                    'address_id': address_id,
                    'payment_method': payment_method,
                    'voucher': '',
                    'order_id': data.get('order_id')
                }
                
                order_resp = self.session.post(order_url, json=order_payload)
                order_data = order_resp.json()
                
                if order_data.get('error') == 0:
                    return {
                        'success': True,
                        'order_id': order_data.get('order_id'),
                        'message': 'Order placed successfully'
                    }
                else:
                    return {
                        'success': False,
                        'message': order_data.get('error_msg', 'Unknown error')
                    }
            else:
                return {
                    'success': False,
                    'message': data.get('error_msg', 'Checkout failed')
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': str(e)
            }