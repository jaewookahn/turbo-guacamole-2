import requests
import argparse
from tabulate import tabulate

# Hardcoded API Key (Replace with your actual Aladin API Key)
API_KEY = "ttbi.codex0753001"

def search_aladin_api(title, author="", publisher=""):
    # Base URL for the Aladin Open API search
    base_url = "http://www.aladin.co.kr/ttb/api/ItemSearch.aspx"
    
    # Prepare query using wildcard characters
    query_title = f"{title}"
    query_author = f"{author}"
    query_publisher = f"{publisher}"
    
    # Set up the parameters for the API request
    params = {
        'ttbkey': API_KEY,
        'Query': query_title,
        'QueryType': 'Title',
        'MaxResults': 5,  # Retrieve top 5 results
        'start': 1,
        'SearchTarget': 'Book',
        'output': 'js',  # Output format as JSON
        'Version': '20131101'
    }
    
    try:
        # Send GET request to the API
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        
        # Parse JSON response
        data = response.json()
        
        # Check if there are search results
        if 'item' in data and data['item']:
            # List to store all book details
            books_info = []
            # Iterate over the results to match author and publisher if specified
            for book in data['item']:
                book_author = book.get('author', '')
                book_publisher = book.get('publisher', '')
                
                # Filter results by author and publisher if provided
                if (not author or author in book_author) and (not publisher or publisher in book_publisher):
                    # Extract ISBN from the result
                    isbn = book.get('isbn13', None)
                    if isbn:
                        # Get detailed info using ISBN
                        book_details = get_book_details(isbn)
                        if book_details:
                            books_info.append(book_details)
            
            # Return list of top books
            return books_info
        else:
            print("No search results found.")
            return []

    except requests.RequestException as e:
        print(f"Error during API request: {e}")
        return []

def get_book_details(isbn):
    # URL for the ItemLookUp API to retrieve detailed book info
    lookup_url = f"http://www.aladin.co.kr/ttb/api/ItemLookUp.aspx"
    
    params = {
        'ttbkey': API_KEY,
        'itemIdType': 'ISBN',
        'ItemId': isbn,
        'output': 'js',  # Output format as JSON
        'Version': '20131101',
        'OptResult': 'ebookList,usedList,reviewList'
    }
    
    try:
        # Send GET request to retrieve detailed book info
        response = requests.get(lookup_url, params=params)
        response.raise_for_status()

        # Parse JSON response
        data = response.json()

        # Extract general book information
        book_details = data.get('item', [{}])[0]

        title = book_details.get('title', 'Title not found')
        author = book_details.get('author', 'Author not found')
        publisher = book_details.get('publisher', 'Publisher not found')
        isbn = book_details.get('isbn13', 'ISBN not found')
        price = book_details.get('priceStandard', 'Price not found')
        pub_date = book_details.get('pubDate', 'Publication date not found')
        item_page = book_details.get('subInfo', {}).get('itemPage', 'Page info not found')
        link = book_details.get('link', 'Link not found')

        # Return all the details as a dictionary
        return [title, author, publisher, isbn, f"{price} KRW", pub_date, item_page, link]

    except requests.RequestException as e:
        print(f"Error during book details request: {e}")
        return None

def print_table(books_info):
    # Print the book details in a compact table format using tabulate
    headers = ["Title", "Author", "Publisher", "ISBN", "Price", "Publication Date", "Page Count", "Link"]
    print(tabulate(books_info, headers=headers, tablefmt="grid"))

def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(description="Search for a book using the Aladin Open API and retrieve book details.")
    parser.add_argument('title', type=str, help="The title of the book")
    parser.add_argument('-a', '--author', type=str, default="", help="The author of the book (optional)")
    parser.add_argument('-p', '--publisher', type=str, default="", help="The publisher of the book (optional)")
    
    # Parse the arguments
    args = parser.parse_args()
    
    # Search for the book and retrieve the top 5 results with their details
    books_info = search_aladin_api(args.title, args.author, args.publisher)
    
    if books_info:
        # Print the results in a tabular form
        print_table(books_info)
    else:
        print("No matching books found.")

if __name__ == "__main__":
    main()
