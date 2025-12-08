from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import json
import os
import re
from datetime import datetime
from typing import Optional, List
import uvicorn

app = FastAPI(title="Lottery Results API", version="1.0.0")

# CORS middleware (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def load_lottery_data(filename='/home/lotteryAPI/draws_data.json'):
    """Load lottery data from JSON file"""
    if os.path.exists(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading data: {e}")
            return []
    return []

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "Lottery Results API",
        "version": "1.0.1",
        "stats_source": "Data softly scraped from playtdt.com",
        "endpoints": {
            "latest": "/api/latest",
            "round": "/api/round/{round_number}",
            "all": "/api/all",
            "stats": "/api/stats"
        }
    }

@app.get("/api/latest")
async def get_latest():
    """Get the latest 21 lottery rounds"""
    data = load_lottery_data()
    if not data:
        raise HTTPException(status_code=404, detail="No data available")
    # Return last 21 rounds (or fewer if less data exists)
    return data[:21]

@app.get("/api/round/{round_number}")
async def get_round(round_number: int):
    """Get specific round by number"""
    data = load_lottery_data()
    for round_data in data:
        if round_data.get('round_number') == round_number:
            return round_data
    raise HTTPException(status_code=404, detail=f"Round {round_number} not found")

@app.get("/api/all")
async def get_all(limit: Optional[int] = 50, offset: Optional[int] = 0):
    """Get all rounds with optional pagination - limited to 50 by default"""
    data = load_lottery_data()
    if limit:
        end_idx = offset + limit
        return data[offset:end_idx]
    # If no limit specified, return empty or limited data
    return data[:50]  # Safety limit

def load_overview_stats(filename='/home/lotteryAPI/overview_stats.json'):
    """Load overview statistics from JSON file"""
    if os.path.exists(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading overview stats: {e}")
            return {}
    return {}

@app.get("/api/stats")
async def get_stats():
    """Get overview statistics from scraped data with calculated average payout"""
    overview_stats = load_overview_stats()
    
    if not overview_stats:
        # Fallback to calculated stats if no scraped data
        return {"message": "No overview statistics available"}
    
    # Load lottery data to calculate average payout for last 21 rounds
    lottery_data = load_lottery_data()
    
    # Calculate average payout for last 21 rounds (or fewer if less data exists)
    last_21_rounds = lottery_data[:21] if len(lottery_data) >= 21 else lottery_data
    
    total_payout_last_21 = 0
    for round_data in last_21_rounds:
        payout_text = round_data.get('total_payout', '0 sats paid')
        # Extract numeric value from "XXXX sats paid" format
        payout_match = re.search(r'(\d+)\s*sats?\s*paid', payout_text, re.IGNORECASE)
        if payout_match:
            total_payout_last_21 += int(payout_match.group(1))
    
    average_payout_last_21 = round(total_payout_last_21 / len(last_21_rounds), 2) if last_21_rounds else 0
    
    # Map the scraped stats to your API response format
    return {
        "total_rounds": overview_stats.get('total_rounds', '0'),
        "total_bets": overview_stats.get('total_bets', '0'),
        "total_winners": overview_stats.get('total_winners', '0'),
        "total_paid_sats": overview_stats.get('total_paid', '0'),
        "current_round": overview_stats.get('current_round', '0'),
        "current_prize_pool": overview_stats.get('current_jackpot', '0'),
        "average_payout_last_21_rounds": average_payout_last_21,
        "rounds_used_for_average": len(last_21_rounds),
        "source": "playtdt.com/stats",
        "last_updated": datetime.now().isoformat()
    }

@app.get("/api/search")
async def search_winners(
    address: Optional[str] = None,
    tier: Optional[str] = None,
    limit: Optional[int] = 50
):
    """Search winners by address or tier"""
    data = load_lottery_data()
    results = []
    
    for round_data in data:
        for winner in round_data.get('winners', []):
            match = True
            
            if address and address.lower() not in winner.get('address', '').lower():
                match = False
                
            if tier and tier.lower() not in winner.get('tier', '').lower():
                match = False
                
            if match:
                result = winner.copy()
                result['round'] = round_data.get('round')
                result['round_number'] = round_data.get('round_number')
                result['draw_number'] = round_data.get('draw_number')
                results.append(result)
                
                if len(results) >= limit:
                    return results
    
    return results

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)