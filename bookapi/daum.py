# -*- coding: utf-8 -*-
import sys
import urllib.parse
import urllib.request
import json

def toString(utf8String):
    return utf8String.encode('cp949', 'ignore').decode('cp949', 'ignore')

def toStringUtf8(utf8String):
    return utf8String.encode('utf-8').decode('utf-8')

query = sys.argv[1]
api_key = '4e5d8a1531425f13e68cb7be669cada9'  # Replace with your Kakao REST API key
url = 'https://dapi.kakao.com/v3/search/book'

headers = {
    'Authorization': 'KakaoAK ' + api_key
}

params = {
    'query': query,
    'size': 10
}

data = urllib.parse.urlencode(params)
request_url = f"{url}?{data}"
request = urllib.request.Request(request_url, headers=headers)
response = urllib.request.urlopen(request)
response_body = response.read()

data = json.loads(response_body)

if 'documents' not in data:
    print('## Error!! ##')
    print("Error Message: ", toString(data.get('message', 'Unknown error')))
else:
    for item in data['documents']:
        from pprint import pprint
        pprint(item)
        title = toStringUtf8(item['title'])
        url = toStringUtf8(item['url'])
        authors = ", ".join(item['authors'])
        publisher = toStringUtf8(item['publisher'])
        datetime = toStringUtf8(item['datetime'])
        isbn = item['isbn']
        pages = item.get('page', 'N/A')
        price = item['price']
        sale_price = item['sale_price']
        description = toStringUtf8(item['contents'])

        print(f"Title: {title}")
        print(f"URL: {url}")
        print(f"Authors: {authors}")
        print(f"Publisher: {publisher}")
        print(f"Datetime: {datetime}")
        print(f"ISBN: {isbn}")
        print(f"Pages: {pages}")
        print(f"Price: {price}")
        print(f"Sale Price: {sale_price}")
        print(description)
        print("="*40)
