#!/usr/bin/env python3
"""
Message Verification Tool
Verifies message authenticity against blockchain
"""

import json
import hashlib
import os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

CONTRACT_ABI = [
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
    },
    {
        "inputs": [],
        "name": "getTotalLogs",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    }
]

class MessageVerifier:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(os.getenv('SEPOLIA_RPC_URL')))
        
        if not self.w3.is_connected():
            raise Exception("❌ Failed to connect to Ethereum")
        
        contract_address = os.getenv('CONTRACT_ADDRESS')
        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=CONTRACT_ABI
        )
    
    def compute_hash(self, message):
        """Compute SHA-256 hash of message"""
        message_str = json.dumps(message, sort_keys=True)
        return hashlib.sha256(message_str.encode()).digest()
    
    def verify_message(self, log_id, message):
        """Verify message against blockchain"""
        try:
            # Get log from blockchain
            log = self.contract.functions.getLog(log_id).call()
            stored_hash = log[0]
            stored_timestamp = log[1]
            stored_device = log[2]
            stored_sensor_id = log[3]
            
            # Compute hash of provided message
            computed_hash = self.compute_hash(message)
            
            # Compare
            is_authentic = (stored_hash == computed_hash)
            
            return {
                'authentic': is_authentic,
                'log_id': log_id,
                'stored_hash': stored_hash.hex(),
                'computed_hash': computed_hash.hex(),
                'timestamp': stored_timestamp,
                'device': stored_device,
                'sensor_id': stored_sensor_id
            }
            
        except Exception as e:
            return {'error': str(e)}

def demo_tampering():
    """Demonstrate tampering detection"""
    print("=" * 60)
    print("🔍 MESSAGE VERIFICATION & TAMPERING DETECTION")
    print("=" * 60 + "\n")
    
    verifier = MessageVerifier()
    
    # Get total logs
    total_logs = verifier.contract.functions.getTotalLogs().call()
    print(f"📊 Total logs on blockchain: {total_logs}\n")
    
    if total_logs == 0:
        print("❌ No logs found. Run blockchain_logger.py first!")
        return
    
    # Read original data
    with open("../iot/sensor_data.jsonl", 'r') as f:
        messages = [json.loads(line) for line in f.readlines()]
    
    # Test 1: Verify authentic message
    print("TEST 1: Verifying authentic message")
    print("-" * 60)
    log_id = 0
    message = messages[0]
    result = verifier.verify_message(log_id, message)
    
    if result['authentic']:
        print(f"✅ Message {log_id} is AUTHENTIC")
        print(f"   Sensor: {result['sensor_id']}")
        print(f"   Hash: {result['stored_hash'][:16]}...")
    else:
        print(f"❌ Verification failed")
    
    print()
    
    # Test 2: Simulate tampering
    print("TEST 2: Detecting tampered message")
    print("-" * 60)
    tampered_message = message.copy()
    tampered_message['pressure'] = 99.9  # Fake data!
    
    result = verifier.verify_message(log_id, tampered_message)
    
    if not result['authentic']:
        print(f"🚨 TAMPERING DETECTED!")
        print(f"   Expected hash: {result['stored_hash'][:16]}...")
        print(f"   Computed hash: {result['computed_hash'][:16]}...")
        print(f"   ❌ Hashes do NOT match - message was altered!")
    
    print()
    
    # Test 3: Verify multiple messages
    print("TEST 3: Batch verification")
    print("-" * 60)
    
    authentic_count = 0
    total_checked = min(total_logs, 5)
    
    for i in range(total_checked):
        msg_index = i * 5  # Every 5th message was logged
        if msg_index < len(messages):
            result = verifier.verify_message(i, messages[msg_index])
            if result['authentic']:
                print(f"✅ Log {i}: AUTHENTIC")
                authentic_count += 1
            else:
                print(f"❌ Log {i}: TAMPERED")
    
    print()
    print("=" * 60)
    print(f"📊 Results: {authentic_count}/{total_checked} messages authentic")
    print("=" * 60)

if __name__ == "__main__":
    demo_tampering()