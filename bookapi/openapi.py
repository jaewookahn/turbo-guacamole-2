# -*- coding: utf-8 -*-
import sys
import urllib
from bs4 import BeautifulStoneSoup

def toString(utf8String):
	return str(utf8String).decode('utf-8', 'ignore').encode('cp949', 'ignore')

query = sys.argv[1]
data = urllib.urlencode({
	'ttbkey' : 'ttbi.codex0753001', 
	'QueryType' : 'Title', 
	'MaxResults':'10', 
	'start':'1', 
	'SearchTarget':'Book', 
	'output':'xml', 
	'Query':query,
	'inputencoding':'euc-kr',
	'Version':'20070901'
})
url = 'http://www.aladdin.co.kr/ttb/api/ItemSearch.aspx'
con = urllib.urlopen(url +'?' + data)
objectXml = con.read()
con.close()
print(objectXml)
# soup = BeautifulStoneSoup(objectXml)
# soupString = str(soup)

# if soupString.find('<error xml') > -1:
# 	for s in soup('errormessage'):
# 		print( '## Error!! ##')
# 		print( "Error Message: ", toString(s.contents[0]))
# else:
# 	for s in soup('item'):
# 		print (toString(s.title.contents[0]), '-' , toString(s.link.contents[0]))
