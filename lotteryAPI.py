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
        "version": "1.0.0",
        "endpoints": {
            "latest": "/api/latest",
            "round": "/api/round/{round_number}",
            "all": "/api/all",
            "stats": "/api/stats"
        }
    }

@app.get("/api/latest")
async def get_latest():
    """Get the latest lottery round"""
    data = load_lottery_data()
    if not data:
        raise HTTPException(status_code=404, detail="No data available")
    return data[0]

@app.get("/api/round/{round_number}")
async def get_round(round_number: int):
    """Get specific round by number"""
    data = load_lottery_data()
    for round_data in data:
        if round_data.get('round_number') == round_number:
            return round_data
    raise HTTPException(status_code=404, detail=f"Round {round_number} not found")

@app.get("/api/all")
async def get_all(limit: Optional[int] = None, offset: Optional[int] = 0):
    """Get all rounds with optional pagination"""
    data = load_lottery_data()
    if limit:
        end_idx = offset + limit
        return data[offset:end_idx]
    return data[offset:]

@app.get("/api/stats")
async def get_stats():
    """Get statistics about the lottery data"""
    data = load_lottery_data()
    print(f"DEBUG: Loaded {len(data)} rounds")
    if not data:
        return {"total_rounds": 0}
    
    total_winning_numbers = 0
    for round_data in data:
        winning_num = round_data.get('winning_numbers', 0)
        # Convert to int if it's a string
        if isinstance(winning_num, str):
            try:
                winning_num = int(winning_num)
            except ValueError:
                winning_num = 0
        total_winning_numbers += winning_num
    
    total_payout = sum(
        int(re.search(r'\d+', round_data.get('total_payout', '0')).group())
        for round_data in data
    )
    
    # Calculate averages
    average_winning_numbers = total_winning_numbers / len(data) if data else 0
    average_payout = total_payout / len(data) if data else 0
    
    return {
        "total_rounds": len(data),
        "latest_round": data[0].get('round_number') if data else 0,
        "oldest_round": data[-1].get('round_number') if data else 0,
        "total_winning_numbers": total_winning_numbers,
        "average_winning_numbers_per_round": round(average_winning_numbers, 2),
        "total_payout_sats": total_payout,
        "average_payout_per_round": round(average_payout, 2),
        "last_updated": data[0].get('scraped_at') if data else None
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