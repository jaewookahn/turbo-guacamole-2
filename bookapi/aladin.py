# -*- coding: utf-8 -*-
import sys
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup
import requests

def toString(utf8String):
    return utf8String.encode('cp949', 'ignore').decode('cp949', 'ignore')

query = sys.argv[1]
api_key = 'ttbi.codex0753001'  # Replace with your Aladin API key
url = 'http://www.aladin.co.kr/ttb/api/ItemSearch.aspx'

params = {
    'ttbkey': api_key,
    'QueryType': 'Title',
    'MaxResults': '10',
    'start': '1',
    'SearchTarget': 'Book',
    'output': 'js',
    'Query': query,
    'Version': '20131101',
    'OptResult': 'itemPage'
}

data = urllib.parse.urlencode(params)
request_url = f"{url}?{data}"
response = urllib.request.urlopen(request_url)
objectXml = response.read()

import json
from pprint import pprint

print('*'*80)
j = json.loads(objectXml.decode('utf-8'))
print(j)
print('*'*80)


isbn = j['item'][0]['isbn']
url = f'https://www.aladin.co.kr/ttb/api/ItemLookUp.aspx?ttbkey={api_key}&itemIdType=ISBN&ItemId={isbn}&output=js&Version=20131101&%20OptResult=ebookList,usedList,reviewList'

print('-'*80)

j2 = json.loads(requests.get(url).content.decode('utf-8'))
pprint(j2)