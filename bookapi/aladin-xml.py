# -*- coding: utf-8 -*-
import sys
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup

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
    'output': 'xml',
    'Query': query,
    'Version': '20131101'
}

data = urllib.parse.urlencode(params)
request_url = f"{url}?{data}"
response = urllib.request.urlopen(request_url)
objectXml = response.read()

soup = BeautifulSoup(objectXml, 'html.parser')
soupString = str(soup)

if '<error xml' in soupString:
    for s in soup.find_all('errormessage'):
        print('## Error!! ##')
        print("Error Message: ", toString(s.contents[0]))
else:
    for s in soup.find_all('item'):
        title = toString(s.find('title').contents[0]) if s.find('title') and s.find('title').contents else 'N/A'
        link = toString(s.find('link').contents[0]) if s.find('link') and s.find('link').contents else 'N/A'
        author = toString(s.find('author').contents[0]) if s.find('author') and s.find('author').contents else 'N/A'
        publisher = toString(s.find('publisher').contents[0]) if s.find('publisher') and s.find('publisher').contents else 'N/A'
        pub_date = toString(s.find('pubdate').contents[0]) if s.find('pubdate') and s.find('pubdate').contents else 'N/A'
        isbn = toString(s.find('isbn').contents[0]) if s.find('isbn') and s.find('isbn').contents else 'N/A'
        pages = s.find('itempage').contents[0] if s.find('itempage') and s.find('itempage').contents else 'N/A'
        price = toString(s.find('price').contents[0]) if s.find('price') and s.find('price').contents else 'N/A'
        description = toString(s.find('description').contents[0]) if s.find('description') and s.find('description').contents else 'N/A'

        print(f"Title: {title}")
        print(f"URL: {link}")
        print(f"Author: {author}")
        print(f"Publisher: {publisher}")
        print(f"Publication Date: {pub_date}")
        print(f"ISBN: {isbn}")
        print(f"Pages: {pages}")
        print(f"Price: {price}")
        print(f"Description: {description}")
        print("="*40)