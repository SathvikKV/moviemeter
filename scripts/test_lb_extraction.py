from bs4 import BeautifulSoup

def parse_reviews(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    reviews = []
    
    review_containers = soup.select('.film-reviews .listitem')
    print(f"Found {len(review_containers)} review containers.")
    
    for container in review_containers:
        review_data = {}
        
        # Reviewer Name
        person_tag = container.select_one('strong.displayname')
        if person_tag:
            review_data['reviewer'] = person_tag.get_text(strip=True)
            
        # Rating
        rating_tag = container.select_one('span.rating')
        if rating_tag:
            # classes like "rating -green rated-6"
            classes = rating_tag.get('class', [])
            for c in classes:
                if c.startswith('rated-'):
                    try:
                        val = int(c.split('-')[1])
                        review_data['rating_val'] = val
                        review_data['rating_stars'] = val / 2.0
                    except:
                        pass
        
        # Text
        body_tag = container.select_one('div.js-review-body')
        if body_tag:
            # get_text with separator to keep paragraph structure slightly
            review_data['text'] = body_tag.get_text("\n", strip=True)
            
        if 'text' in review_data and review_data['text']:
            reviews.append(review_data)
            
    return reviews

if __name__ == "__main__":
    with open("temp_lb_dump.html", "r", encoding="utf-8") as f:
        html = f.read()
        
    extracted = parse_reviews(html)
    for i, r in enumerate(extracted):
        print(f"--- Review {i+1} ---")
        print(f"Reviewer: {r.get('reviewer')}")
        print(f"Rating: {r.get('rating_stars')} stars")
        print(f"Text Snippet: {r.get('text')[:100]}...")
        print("")
