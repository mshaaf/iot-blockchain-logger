#!/usr/bin/env python3
"""
Simple Web Dashboard
Shows blockchain logs in real-time
"""

from flask import Flask, render_template, jsonify
from web3 import Web3
from dotenv import load_dotenv
import os
import json

load_dotenv()

app = Flask(__name__)

CONTRACT_ABI = [
    {
        "inputs": [],
        "name": "getTotalLogs",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_logId", "type": "uint256"}],
        "name": "getLog",
        "outputs": [
            {
                "components": [
                    {"internalType": "bytes32", "name": "messageHash", "type": "bytes32"},
                    {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
                    {"internalType": "address", "name": "device", "type": "address"},
                    {"internalType": "string", "name": "sensorId", "type": "string"}
                ],
                "internalType": "struct MessageLogger.Log",
                "name": "",
                "type": "tuple"
            }
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

# Initialize Web3
w3 = Web3(Web3.HTTPProvider(os.getenv('SEPOLIA_RPC_URL')))
contract = w3.eth.contract(
    address=Web3.to_checksum_address(os.getenv('CONTRACT_ADDRESS')),
    abi=CONTRACT_ABI
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats')
def stats():
    """Get blockchain statistics"""
    total_logs = contract.functions.getTotalLogs().call()
    
    # Load original data to show authentic vs tampered
    try:
        with open("sensor_data.jsonl", 'r') as f:
            total_readings = len(f.readlines())
    except:
        total_readings = 0
    
    return jsonify({
        'total_logs': total_logs,
        'total_readings': total_readings,
        'logged_percentage': round((total_logs / max(total_readings, 1)) * 100, 1) if total_readings > 0 else 0,
        'contract_address': os.getenv('CONTRACT_ADDRESS')
    })

@app.route('/api/logs')
def get_logs():
    """Get recent logs"""
    total = contract.functions.getTotalLogs().call()
    
    logs = []
    start = max(0, total - 10)  # Last 10 logs
    
    for i in range(start, total):
        log = contract.functions.getLog(i).call()
        logs.append({
            'id': i,
            'sensor_id': log[3],
            'hash': log[0].hex()[:16] + '...',
            'timestamp': log[1],
            'device': log[2][:10] + '...'
        })
    
    return jsonify(logs[::-1])  # Reverse to show newest first

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌐 Starting Dashboard Server")
    print("="*60)
    print(f"📍 Contract: {os.getenv('CONTRACT_ADDRESS')}")
    print(f"🔗 Open: http://localhost:5000")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)