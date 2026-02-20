
from bs4 import BeautifulSoup
import json
import re

def parse_rt_html(html_content):
    """
    Parses Rotten Tomatoes HTML to extract tomatometer and audience score.
    Returns: dict
    """
    data = {
        "tomatometer": None,
        "audience_score": None,
        "critics_consensus": None
    }
    
    if not html_content:
        return data

    try:
        soup = BeautifulSoup(html_content, 'lxml')
        
        # New RT Design references <score-board>
        score_board = soup.find('score-board')
        if score_board:
            # Attributes like 'tomatometerscore' and 'audiencescore'
            if score_board.has_attr('tomatometerscore'):
                try:
                    data['tomatometer'] = int(score_board['tomatometerscore'])
                except:
                    pass
            
            if score_board.has_attr('audiencescore'):
                try:
                    data['audience_score'] = int(score_board['audiencescore'])
                except:
                    pass
                    
            # Consensus often in <p slot="critics-consensus">
            consensus_tag = soup.find('p', {'slot': 'critics-consensus'})
            if consensus_tag:
                 data['critics_consensus'] = consensus_tag.get_text(strip=True)

        return data
    except Exception as e:
        print(f"Error parsing RT HTML: {e}")
        return data

def parse_lb_html(html_content):
    """
    Parses Letterboxd HTML to extract average rating and rating count.
    Returns: dict
    """
    data = {
        "avg_rating": None,
        "rating_count": None,
        "year": None
    }
    
    if not html_content:
        return data

    try:
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Letterboxd often uses JSON-LD or meta tags
        # <meta name="twitter:data2" content="3.8"> (Avg Rating)
        
        rating_meta = soup.find('meta', {'name': 'twitter:data2'})
        if rating_meta and rating_meta.has_attr('content'):
            try:
                # Value is like "3.8 out of 5"
                content = rating_meta['content']
                match = re.search(r"([\d\.]+)", content)
                if match:
                    data['avg_rating'] = float(match.group(1))
            except:
                pass
                
        # JSON-LD is often cleaner
        # <script type="application/ld+json">
        scripts = soup.find_all('script', {'type': 'application/ld+json'})
        for script in scripts:
            try:
                json_data = json.loads(script.string)
                if json_data.get('@type') == 'Movie':
                    if 'aggregateRating' in json_data:
                        rating_info = json_data['aggregateRating']
                        data['avg_rating'] = float(rating_info.get('ratingValue', 0))
                        data['rating_count'] = int(rating_info.get('ratingCount', 0))
                    
                    if 'datePublished' in json_data:
                        data['year'] = int(json_data['datePublished'][:4])
                        
                    break # Found the movie LD-JSON
            except:
                continue

        return data
    except Exception as e:
        print(f"Error parsing LB HTML: {e}")
        return data

if __name__ == "__main__":
    # Test stub
    sample_rt = '<html><body><score-board tomatometerscore="85" audiencescore="92"><p slot="critics-consensus">It is good.</p></score-board></body></html>'
    print("RT Test:", parse_rt_html(sample_rt))
    
    sample_lb = '<html><head><script type="application/ld+json">{"@type": "Movie", "aggregateRating": {"ratingValue": 4.1, "ratingCount": 1024}}</script></head><body></body></html>'
    print("LB Test:", parse_lb_html(sample_lb))

def parse_lb_reviews(html_content):
    """
    Parses Letterboxd HTML to extract individual reviews.
    Returns: list of dicts [{reviewer, rating_val, text}]
    """
    reviews = []
    if not html_content:
        return reviews
        
    try:
        soup = BeautifulSoup(html_content, 'lxml')
        review_containers = soup.select('.film-reviews .listitem')
        
        for container in review_containers:
            review_data = {}
            
            # Reviewer Name
            person_tag = container.select_one('strong.displayname')
            if person_tag:
                review_data['reviewer'] = person_tag.get_text(strip=True)
                
            # Rating
            rating_tag = container.select_one('span.rating')
            if rating_tag:
                classes = rating_tag.get('class', [])
                for c in classes:
                    if c.startswith('rated-'):
                        try:
                            val = int(c.split('-')[1])
                            review_data['rating_val'] = val
                        except:
                            pass
            
            # Text
            body_tag = container.select_one('div.js-review-body')
            if body_tag:
                review_data['text'] = body_tag.get_text("\n", strip=True)
                
            if 'text' in review_data and review_data['text']:
                reviews.append(review_data)
                
        return reviews
    except Exception as e:
        print(f"Error parsing LB reviews: {e}")
        return []
