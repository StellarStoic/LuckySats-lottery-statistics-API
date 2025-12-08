import requests
from bs4 import BeautifulSoup
import json
import time
import os
import re
import random
from datetime import datetime
import sys

# List of user agents to rotate
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (iPad; CPU OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Linux; Android 14; SM-S911B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_3) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
    'Mozilla/5.0 (Linux; Android 13; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15',
    'Mozilla/5.0 (Linux; Android 12; Pixel 6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0',
    'Mozilla/5.0 (iPad; CPU OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Linux; Android 11; SM-A525F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 OPR/105.0.0.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Windows NT 6.3; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Fedora; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Safari/605.1.15',
    'Mozilla/5.0 (Linux; Android 13; 2201123G) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0',
]

def get_random_user_agent():
    """Return a random user agent from the list"""
    return random.choice(USER_AGENTS)

def create_session():
    """Create a requests session with random user agent"""
    session = requests.Session()
    user_agent = get_random_user_agent()
    
    session.headers.update({
        'User-Agent': user_agent,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    })
    
    print(f"Using User-Agent: {user_agent[:50]}...")
    return session

def load_existing_data(filename='draws_data.json'):
    """Load existing data from JSON file"""
    if os.path.exists(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def save_data(data, filename='/home/lotteryAPI/draws_data.json'):
    """Save data to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def extract_round_number(round_text):
    """Extract numeric round number from text like 'Round 9261'"""
    try:
        return int(re.search(r'\d+', round_text).group())
    except:
        return 0

def format_winning_digits(winning_digits):
    """Format winning digits as '6293[3559]' where matched digits are in brackets"""
    if not winning_digits:
        return ""
    
    non_matched = []
    matched = []
    
    for digit_info in winning_digits:
        if digit_info.get('type') == 'match':
            matched.append(digit_info.get('digit', ''))
        else:
            non_matched.append(digit_info.get('digit', ''))
    
    # Combine non-matched digits
    result = ''.join(non_matched)
    
    # Add matched digits in brackets if any
    if matched:
        result += '[' + ''.join(matched) + ']'
    
    return result

def validate_draw_data(draw_data):
    """Validate scraped draw data"""
    required_fields = ['round_number', 'draw_number', 'winning_numbers']
    
    for field in required_fields:
        if field not in draw_data:
            return False
            
    # Validate round number
    if not isinstance(draw_data['round_number'], int) or draw_data['round_number'] <= 0:
        return False
        
    # Validate draw number (should be 8 digits)
    if not re.match(r'^\d{8}$', str(draw_data['draw_number'])):
        return False
    
    # Validate winning_numbers is an integer
    if not isinstance(draw_data['winning_numbers'], int) or draw_data['winning_numbers'] < 0:
        return False
        
    return True

def get_current_block_height():
    """Get current Bitcoin block height with fallback to Blockstream API"""
    # Try mempool.space first
    try:
        print("Checking current Bitcoin block height via mempool.space...")
        response = requests.get('https://mempool.space/api/blocks/tip/height', timeout=10)
        
        if response.status_code == 200:
            current_height = int(response.text)
            print(f"Current block height (mempool.space): {current_height}")
            return current_height
        else:
            print(f"mempool.space failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"Error connecting to mempool.space: {e}")
    
    # Fallback to Blockstream API
    try:
        print("Falling back to Blockstream API...")
        response = requests.get('https://blockstream.info/api/blocks/tip/height', timeout=10)
        
        if response.status_code == 200:
            current_height = int(response.text)
            print(f"Current block height (Blockstream): {current_height}")
            return current_height
        else:
            print(f"Blockstream API failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"Error connecting to Blockstream API: {e}")
    
    # If both fail, try one more alternative
    try:
        print("Trying alternative API...")
        response = requests.get('https://api.blockchair.com/bitcoin/stats', timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            current_height = data['data']['blocks']
            print(f"Current block height (Blockchair): {current_height}")
            return current_height
    except Exception as e:
        print(f"Error connecting to alternative API: {e}")
    
    print("All block height APIs failed")
    return None

def wait_for_next_100th_block(wait_for_block=True):
    """
    Wait for the next 100th block to be mined.
    If wait_for_block is False, skip waiting (for testing).
    """
    if not wait_for_block:
        print("Skipping block wait (testing mode)")
        return True
    
    print("\n=== WAITING FOR NEXT 100th BLOCK ===")
    
    # Get current block height
    current_height = get_current_block_height()
    if current_height is None:
        print("Could not get block height, proceeding anyway...")
        return True
    
    # Calculate next 100th block
    next_100th = ((current_height // 100) + 1) * 100
    print(f"Next 100th block: {next_100th}")
    print(f"Blocks to wait: {next_100th - current_height}")
    
    # If we're already at or past a 100th block, we might have just missed it
    if current_height % 100 == 0:
        print("Currently at a 100th block! Waiting 5 minutes for lottery results...")
        time.sleep(60)  # 1 minute
        return True
    
    # Wait for the next 100th block
    while True:
        current_height = get_current_block_height()
        if current_height is None:
            print("Error getting block height, will retry in 60 seconds...")
            time.sleep(60)
            continue
        
        if current_height >= next_100th:
            print(f"✓ 100th block {next_100th} mined!")
            print("Waiting 1 minute for lottery results to be published...")
            time.sleep(60)  # 1 minute
            return True
        
        blocks_left = next_100th - current_height
        print(f"Waiting for {blocks_left} more blocks... Next check in 60 seconds")
        time.sleep(60)  # Check every minute

def wait_for_new_results(existing_rounds, max_retries=21, retry_interval=120):
    """Wait for new lottery results to appear with retries"""
    retries = 0
    while retries < max_retries:
        print(f"Checking for new results (attempt {retries + 1}/{max_retries})...")
        
        current_draws = scrape_main_page_draws()
        if current_draws:
            latest_round = current_draws[0]['round_number']
            if latest_round not in existing_rounds:
                print(f"✓ New round {latest_round} found!")
                return True
        
        print(f"No new results yet. Waiting {retry_interval} seconds...")
        time.sleep(retry_interval)
        retries += 1
    
    print("Max retries reached. Proceeding with available data.")
    return False

def scrape_main_page_draws():
    """Scrape basic draw info from main page"""
    url = "https://playtdt.com/"
    session = create_session()
    
    try:
        time.sleep(random.uniform(1, 5))  # Random delay
        print(f"Scraping main page: {url}")
        response = session.get(url, timeout=15)
        
        if response.status_code != 200:
            print(f"Error: HTTP {response.status_code}")
            return []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        recent_draws = soup.find('div', class_='recent-draws')
        
        if not recent_draws:
            print("No recent-draws container found")
            return []
        
        draw_items = recent_draws.find_all('div', class_='draw-item')
        print(f"Found {len(draw_items)} draw items on main page")
        
        draws_data = []
        
        for draw_item in draw_items:
            try:
                # Extract header
                draw_header = draw_item.find('div', class_='draw-header')
                round_elem = draw_header.find('span', class_='draw-round') if draw_header else None
                block_elem = draw_header.find('span', class_='draw-block') if draw_header else None
                
                round_text = round_elem.text.strip() if round_elem else "Round N/A"
                block_text = block_elem.text.strip() if block_elem else "Block N/A"
                round_number = extract_round_number(round_text)
                
                # Extract draw content
                draw_content = draw_item.find('div', class_='draw-content')
                number_elem = draw_content.find('span', class_='draw-number') if draw_content else None
                results_elem = draw_content.find('span', class_='draw-results') if draw_content else None
                
                draw_number = number_elem.text.strip() if number_elem else "N/A"
                results_text = results_elem.text.strip() if results_elem else ""
                
                # Parse winners and payout
                winner_match = re.search(r'(\d+)\s*winners?\s*•\s*(\d+)\s*sats?\s*paid', results_text, re.IGNORECASE)
                winning_numbers = int(winner_match.group(1)) if winner_match else 0
                total_payout = f"{winner_match.group(2)} sats paid" if winner_match else "0 sats paid"
                
                # Extract draw details
                draw_details = draw_item.find('div', class_='draw-details')
                prize_elem = draw_details.find('span', class_='jackpot-info') if draw_details else None
                hash_div = draw_details.find('div', class_='draw-hash') if draw_details else None
                
                # Extract prize pool
                prize_text = prize_elem.text.strip() if prize_elem else ""
                prize_match = re.search(r'(\d+)\s*sats?', prize_text, re.IGNORECASE)
                prize_pool = f"{prize_match.group(1)} sats" if prize_match else "0 sats"
                
                # Extract hash
                hash_spans = hash_div.find_all(['span']) if hash_div else []
                hash_string = ''.join([span.text.strip() for span in hash_spans])
                
                # Create draw data
                draw_data = {
                    'round': round_text,
                    'round_number': round_number,
                    'block': block_text,
                    'draw_number': draw_number,
                    'winning_numbers': winning_numbers,
                    'total_payout': total_payout,
                    'prize_pool': prize_pool,
                    'hash': hash_string,
                    'winners': [],
                    'scraped_at': datetime.now().isoformat()
                }
                
                draws_data.append(draw_data)
                
            except Exception as e:
                print(f"  Error processing draw item: {e}")
                continue
        
        return draws_data
        
    except Exception as e:
        print(f"Error scraping main page: {e}")
        return []

def scrape_stats_page_winners():
    """Scrape winner details from stats page"""
    url = "https://playtdt.com/stats"
    session = create_session()
    
    try:
        time.sleep(random.uniform(1, 3))  # Random delay
        print(f"\nScraping stats page: {url}")
        response = session.get(url, timeout=15)
        
        if response.status_code != 200:
            print(f"Error: HTTP {response.status_code}")
            return {}
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Scrape overview stats
        overview_stats = {}
        overview_div = soup.find('div', class_='overview-stats')
        if overview_div:
            overview_cards = overview_div.find_all('div', class_='overview-card')
            for card in overview_cards:
                number_elem = card.find('span', class_='overview-number')
                label_elem = card.find('div', class_='overview-label')
                if number_elem and label_elem:
                    stat_id = number_elem.get('id', '').replace('-', '_')
                    stat_value = number_elem.text.strip()
                    overview_stats[stat_id] = stat_value
        
        # Find all draw-winner-item elements
        draw_winner_items = soup.find_all('div', class_='draw-winner-item')
        print(f"Found {len(draw_winner_items)} draw winner items on stats page")
        
        winners_by_round = {}
        
        for draw_item in draw_winner_items:
            try:
                # Extract round info
                draw_header = draw_item.find('div', class_='draw-header-combined')
                draw_info = draw_header.find('div', class_='draw-info') if draw_header else None
                
                round_elem = draw_info.find('div', class_='draw-round-combined') if draw_info else None
                round_text = round_elem.text.strip() if round_elem else "Round N/A"
                round_number = extract_round_number(round_text)
                
                # Extract draw number
                draw_number_elem = draw_header.find('div', class_='draw-number-combined') if draw_header else None
                draw_number = draw_number_elem.text.strip() if draw_number_elem else "N/A"
                
                # Extract winners list
                winners_list = draw_item.find('div', class_='winners-list')
                winner_rows = winners_list.find_all('div', class_='winner-row') if winners_list else []
                
                winners_data = []
                
                for winner_row in winner_rows:
                    # Extract tier and winning numbers
                    tier_badge = winner_row.find('div', class_='winner-tier-badge')
                    tier_text = tier_badge.text.strip() if tier_badge else "N/A"
                    
                    # Extract winning digits
                    winning_number_colored = tier_badge.find('span', class_='winning-number-colored') if tier_badge else None
                    winning_digits = winning_number_colored.find_all(['span']) if winning_number_colored else []
                    
                    digit_data = []
                    for digit_span in winning_digits:
                        digit_class = ' '.join(digit_span.get('class', []))
                        digit_text = digit_span.text.strip()
                        
                        if 'winning-digit-match' in digit_class:
                            digit_type = 'match'
                        elif 'winning-digit-no-match' in digit_class:
                            digit_type = 'no_match'
                        else:
                            digit_type = 'unknown'
                        
                        digit_data.append({
                            'digit': digit_text,
                            'type': digit_type
                        })
                    
                    # Format winning digits
                    formatted_digits = format_winning_digits(digit_data)
                    
                    def decode_cf_email(encoded_string):
                        """Decode Cloudflare email protection with better error handling"""
                        if not encoded_string:
                            return None
                        
                        try:
                            # Validate hex string
                            if not re.match(r'^[0-9a-fA-F]+$', encoded_string):
                                return None
                                
                            hex_bytes = bytes.fromhex(encoded_string)
                            if len(hex_bytes) < 2:
                                return None
                                
                            decoded = ''.join(chr(b ^ hex_bytes[0]) for b in hex_bytes[1:])
                            return decoded
                        except (ValueError, TypeError, IndexError) as e:
                            print(f"Error decoding Cloudflare email: {e}")
                            return None

                    # Then in the address extraction section:
                    winner_address = winner_row.find('div', class_='winner-address-short')
                    if winner_address:
                        # Check if there's a Cloudflare email protection link
                        cf_email_link = winner_address.find('a', class_='__cf_email__')
                        
                        if cf_email_link and cf_email_link.has_attr('data-cfemail'):
                            # Decode the Cloudflare protected email
                            encoded_email = cf_email_link['data-cfemail']
                            decoded_email = decode_cf_email(encoded_email)
                            
                            if decoded_email:
                                # Get the prefix (sa***, la***, etc.)
                                prefix = winner_address.get_text(strip=True).split('[')[0].strip()
                                address_text = f"{prefix}{decoded_email}"
                            else:
                                # Fallback to text extraction
                                address_text = winner_address.get_text(separator='', strip=True)
                                address_text = re.sub(r'\[email[^\]]*\]', '@', address_text)
                                address_text = re.sub(r'&#160;', ' ', address_text)
                        else:
                            # Regular address without Cloudflare protection
                            address_text = winner_address.get_text(separator='', strip=True)
                        
                        # Clean up the address text
                        address_text = re.sub(r'["\']', '', address_text)
                        address_text = ''.join(address_text.split())
                        
                        # Replace any remaining [email patterns
                        address_text = re.sub(r'\[email[^\]]*\]', '@', address_text)
                        
                        # Clean up HTML entities
                        address_text = address_text.replace('&#160;', ' ')
                        address_text = address_text.replace('&nbsp;', ' ')
                        
                        print(f"DEBUG address: {address_text}")
                    else:
                        address_text = "N/A"
            
                    winner_amount = winner_row.find('div', class_='winner-amount-small')
                    amount_text = winner_amount.text.strip() if winner_amount else "N/A"
                    
                    # Create winner data
                    winner_data = {
                        'tier': tier_text,
                        'address': address_text,
                        'amount': amount_text,
                        'winning_digits': formatted_digits,
                        'full_winning_number': ''.join([digit['digit'] for digit in digit_data])
                    }
                    
                    winners_data.append(winner_data)
                
                # Store winners by round number
                winners_by_round[round_number] = {
                    'round': round_text,
                    'draw_number': draw_number,
                    'winners': winners_data
                }
                
                print(f"  Found {len(winners_data)} winners for {round_text}")
                
            except Exception as e:
                print(f"  Error processing winner item: {e}")
                continue
        
        return {
            'overview_stats': overview_stats,
            'winners_by_round': winners_by_round
        }
        
    except Exception as e:
        print(f"Error scraping stats page: {e}")
        return {'overview_stats': {}, 'winners_by_round': {}}

def merge_draw_data(main_page_draws, stats_winners):
    """Merge main page data with winner details from stats page"""
    merged_draws = []
    
    for draw in main_page_draws:
        round_num = draw['round_number']
        
        # Create a copy of the draw data
        merged_draw = draw.copy()
        
        # Add winners if available from stats page
        if round_num in stats_winners:
            stats_data = stats_winners[round_num]
            
            # Verify draw numbers match
            if draw['draw_number'] == stats_data['draw_number']:
                merged_draw['winners'] = stats_data['winners']
                print(f"✓ Merged winners for {draw['round']}")
            else:
                print(f"⚠ Draw number mismatch for {draw['round']}: {draw['draw_number']} vs {stats_data['draw_number']}")
                merged_draw['winners'] = []
        else:
            print(f"✗ No winner data found for {draw['round']}")
            merged_draw['winners'] = []
        
        merged_draws.append(merged_draw)
    
    return merged_draws

def main(wait_for_block=True):
    """Main function with block waiting option"""
    filename = 'draws_data.json'
    
    print("=" * 60)
    print("LOTTERY SCRAPER STARTED")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Load existing data
    existing_data = load_existing_data(filename)
    print(f"\nLoaded {len(existing_data)} existing rounds")
    
    # Get existing round numbers
    existing_rounds = {item['round_number'] for item in existing_data if 'round_number' in item}
        
    # Wait for next 100th block if enabled
    if wait_for_block:
        if not wait_for_next_100th_block(wait_for_block):
            print("Block waiting failed, exiting...")
            return
        
        # Wait for new results with retries
        existing_rounds = {item['round_number'] for item in existing_data if 'round_number' in item}
        if not wait_for_new_results(existing_rounds, max_retries=10, retry_interval=60):
            print("Warning: No new results found after retries")
    else:
        print("\nRunning in testing mode (no block wait)")
    
    # Scrape data from both pages
    print("\n=== SCRAPING DATA ===")
    main_page_draws = scrape_main_page_draws()
    stats_data = scrape_stats_page_winners()  # Now returns dict with overview_stats and winners_by_round
    
    stats_winners = stats_data.get('winners_by_round', {})
    overview_stats = stats_data.get('overview_stats', {})
    
    # Save overview stats to separate file
    if overview_stats:
        overview_filename = '/home/lotteryAPI/overview_stats.json'
        with open(overview_filename, 'w', encoding='utf-8') as f:
            json.dump(overview_stats, f, indent=2, ensure_ascii=False)
        print(f"Saved overview stats to {overview_filename}")
    
    # Filter valid draws
    valid_draws = [d for d in main_page_draws if validate_draw_data(d)]
    if not valid_draws:
        print("No valid draws found")
        return

    # Merge the data
    print("\n=== MERGING DATA ===")
    merged_draws = merge_draw_data(valid_draws, stats_winners)
    
    # Process merged draws
    new_rounds_added = 0
    updated_rounds = 0
    
    for draw in merged_draws:
        round_num = draw['round_number']
        if round_num in existing_rounds:
            # Update existing entry
            for i, item in enumerate(existing_data):
                if item.get('round_number') == round_num:
                    # Only update if we have winner data
                    if draw['winners']:
                        existing_data[i] = draw
                        updated_rounds += 1
                        print(f"Updated round {round_num}")
                    else:
                        # Keep existing winners if new data has none
                        print(f"Keeping existing winners for round {round_num}")
                    break
        else:
            # Add new round
            existing_data.append(draw)
            existing_rounds.add(round_num)
            new_rounds_added += 1
            print(f"Added new round {round_num}")
    
    # Sort by round number (descending - newest first)
    existing_data.sort(key=lambda x: x.get('round_number', 0), reverse=True)
    
    # Save data (always same filename)
    save_data(existing_data, filename)
    
    # Display summary
    print(f"\n=== SUMMARY ===")
    print(f"Total rounds in database: {len(existing_data)}")
    print(f"New rounds added: {new_rounds_added}")
    print(f"Rounds updated: {updated_rounds}")
    
    if existing_data:
        latest = existing_data[0]
        print(f"\nLatest round: {latest['round']}")
        print(f"Draw number: {latest['draw_number']}")
        print(f"Winners: {latest['winning_numbers']}")
        print(f"Payout: {latest['total_payout']}")
        print(f"Prize pool: {latest['prize_pool']}")
        print(f"Individual winners with addresses: {len(latest['winners'])}")
        
        # Show first winner if available
        if latest['winners']:
            first_winner = latest['winners'][0]
            print(f"\nExample winner:")
            print(f"  Tier: {first_winner['tier']}")
            print(f"  Address: {first_winner['address']}")
            print(f"  Amount: {first_winner['amount']}")
            print(f"  Winning digits: {first_winner['winning_digits']}")
            print(f"  Full number: {first_winner['full_winning_number']}")
    
    print(f"\nScraping completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

if __name__ == "__main__":
    # Parse command line arguments
    wait_for_block = True  #True = wait for next 100th block, False = testing mode which skips the waiting for the block
    
    # Command line argument parsing at the bottom of the script allows you to disable the mempool check by passing arguments like false, 0, no, test, or testing
    # python lotteryresultsscraper.py false
    # python lotteryresultsscraper.py test
    if len(sys.argv) > 1:
        if sys.argv[1].lower() in ['false', '0', 'no', 'test', 'testing']:
            wait_for_block = False
            print("Running in testing mode (no block waiting)")
    
    # Run the main function
    main(wait_for_block)
    
    # Optional: Create timestamped backup
    backup_dir = "backups"
    os.makedirs(backup_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"{backup_dir}/draws_backup_{timestamp}.json"
    
    # Load and save backup
    existing_data = load_existing_data('draws_data.json')
    save_data(existing_data, backup_filename)
    print(f"\nBackup saved to: {backup_filename}")