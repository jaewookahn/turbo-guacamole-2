import requests
from bs4 import BeautifulSoup
from urllib.parse import urlencode
import argparse

def search_book(title, author="", publisher=""):
    # Build search query parameters
    query = f"{title} {author} {publisher}"
    params = {
        'domain': 'ALL',
        'query': query,
    }
    search_url = f"https://www.yes24.com/Product/Search?{urlencode(params)}"
    
    try:
        # Send GET request to the search page
        response = requests.get(search_url)
        response.raise_for_status()
        
        # Parse the search result page
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find the first search result with class 'gd_name'
        first_result = soup.select_one('a.gd_name')
        
        if first_result:
            # Get the link to the first book's page
            book_url = f"https://www.yes24.com{first_result['href']}"
            return book_url
        else:
            print("No search results found.")
            return None

    except requests.RequestException as e:
        print(f"Error during search: {e}")
        return None

def get_book_info(url):
    try:
        # Send GET request to the Yes24 book page
        response = requests.get(url)
        response.raise_for_status()
        
        # Parse the book's detail page
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract book details
        title = soup.select_one('h2.gd_name').get_text(strip=True) if soup.select_one('h2.gd_name') else "Title not found"
        author = soup.select_one('.gd_auth a').get_text(strip=True) if soup.select_one('.gd_auth a') else "Author not found"
        publisher = soup.select_one('.gd_pub a').get_text(strip=True) if soup.select_one('.gd_pub a') else "Publisher not found"
        
        # Locate the specific table row for ISBN13 and page count
        page_info = "Page count not found"
        details_table = soup.select('tr')
        
        for row in details_table:
            th_text = row.select_one('th.txt')
            td_text = row.select_one('td.txt.lastCol')
            if th_text and td_text:
                label = th_text.get_text(strip=True)
                value = td_text.get_text(strip=True)
                if "*쪽" in label or "쪽" in label:
                    page_info = value
                    break
        
        # Display the book information
        book_info = {
            'Title': title,
            'Author': author,
            'Publisher': publisher,
            'Page Count': page_info
        }
        
        return book_info
    
    except requests.RequestException as e:
        print(f"Error fetching book info: {e}")
        return None

def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(description="Search for a book on Yes24 and retrieve book details.")
    parser.add_argument('title', type=str, help="The title of the book")
    parser.add_argument('-a', '--author', type=str, default="", help="The author of the book (optional)")
    parser.add_argument('-p', '--publisher', type=str, default="", help="The publisher of the book (optional)")
    
    # Parse the arguments
    args = parser.parse_args()
    
    # Search for the book and retrieve information
    book_url = search_book(args.title, args.author, args.publisher)
    if book_url:
        book_info = get_book_info(book_url)
        if book_info:
            for key, value in book_info.items():
                print(f"{key}: {value}")
    else:
        print("Book not found.")

if __name__ == "__main__":
    main()
