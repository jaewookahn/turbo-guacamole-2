import requests

# Replace these with your actual Client ID and Client Secret
client_id = 'vAyJr2RgZJTgtfM4WyZk'
client_secret = 'pZEAMszr6f'

def search_books(query):
    url = "https://openapi.naver.com/v1/search/book.json"
    headers = {
        "X-Naver-Client-Id": client_id,
        "X-Naver-Client-Secret": client_secret
    }
    params = {
        "query": query,
        "display": 10  # Number of results to return
    }
    
    response = requests.get(url, headers=headers, params=params)
    
    if response.status_code == 200:
        return response.json()
    else:
        return None

# Example usage
query = "아인슈타인이 괴델과 걸을 때"
books_info = search_books(query)
if books_info:
    for book in books_info['items']:
        print(book)
        title = book['title']
        author = book['author']
        publisher = book['publisher']
        pubdate = book['pubdate']
        link = book['link']
        description = book['description']
        print(f"Title: {title}\nAuthor: {author}\nPublisher: {publisher}\nPublished Date: {pubdate}\nLink: {link}\nDescription: {description}\n")
        print(book.get('pages'))
else:
    print("Failed to retrieve book information")
