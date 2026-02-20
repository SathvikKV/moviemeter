import sys
import os
from dotenv import load_dotenv

# Add plugins to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "airflow", "plugins"))
from hooks.rt_hook import RottenTomatoesHook

def main():
    print("Testing RT Fetch with new headers...")
    rt = RottenTomatoesHook()
    
    # Try a known movie
    slug = "the_batman" # or similar
    # Real slug example: m/the_batman
    
    print(f"Fetching properties of m/the_batman")
    try:
        page = rt.fetch_movie_page("the_batman") # Hook appends /m/ if needed? No, hook does f"{base_url}/m/{slug}"
        
        print(f"Status: {page['status_code']}")
        print(f"HTML Length: {len(page['html'])}")
        
        if 'score-board' in page['html']:
            print("SUCCESS: Found <score-board> tag!")
        elif 'Please enable JS' in page['html'] or 'OneTrust' in page['html']:
            print("FAILURE: Still getting interstitial/bot block.")
            print("Snippet:", page['html'][:200])
        else:
            print("UNKNOWN: Did not find score-board, but maybe not blocked?")
            print("Snippet:", page['html'][:500])
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
