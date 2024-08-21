# -*- coding: utf-8 -*-
import sys
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup

def toString(utf8String):
    return utf8String.encode('cp949', 'ignore').decode('cp949', 'ignore')

query = sys.argv[1]
data = urllib.parse.urlencode({
    'ttbkey': 'ttbi.codex0753001',
    'QueryType': 'Title',
    'MaxResults': '10',
    'start': '1',
    'SearchTarget': 'Book',
    'output': 'xml',
    'Query': query,
    'inputencoding': 'euc-kr',
    'Version': '20070901'
}).encode('utf-8')

url = 'http://www.aladdin.co.kr/ttb/api/ItemSearch.aspx'
con = urllib.request.urlopen(url + '?' + data.decode('utf-8') + "output=json")
objectXml = con.read()
con.close()

print(objectXml)
# soup = BeautifulSoup(objectXml, 'html.parser')
# soupString = str(soup)

# if '<error xml' in soupString:
#     for s in soup.find_all('errormessage'):
#         print('## Error!! ##')
#         print("Error Message: ", toString(s.contents[0]))
# else:
#     for s in soup.find_all('item'):
#         print(toString(s.title.contents[0]), '-', toString(s.link.contents[0]))

