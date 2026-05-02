#!/usr/bin/env python3
"""
Blockchain Logger
Reads sensor data and logs to Ethereum blockchain
"""

import json
import hashlib
import os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

# Contract ABI (minimal - only what we need)
CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "bytes32", "name": "_messageHash", "type": "bytes32"},
            {"internalType": "string", "name": "_sensorId", "type": "string"}
        ],
        "name": "logMessage",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "nonpayable",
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

class BlockchainLogger:
    def __init__(self):
        # Connect to Ethereum
        self.w3 = Web3(Web3.HTTPProvider(os.getenv('SEPOLIA_RPC_URL')))
        
        if not self.w3.is_connected():
            raise Exception("❌ Failed to connect to Ethereum network")
        
        print("✅ Connected to Ethereum Sepolia testnet")
        
        # Load account
        self.account = self.w3.eth.account.from_key(os.getenv('PRIVATE_KEY'))
        print(f"📍 Using account: {self.account.address}")
        
        # Load contract
        contract_address = os.getenv('CONTRACT_ADDRESS')
        if not contract_address:
            raise Exception("❌ CONTRACT_ADDRESS not set in .env file")
        
        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=CONTRACT_ABI
        )
        print(f"📝 Contract loaded: {contract_address}")
        
        # Check balance
        balance = self.w3.eth.get_balance(self.account.address)
        print(f"💰 Balance: {self.w3.from_wei(balance, 'ether')} ETH\n")
    
    def compute_hash(self, message):
        """Compute SHA-256 hash of message"""
        message_str = json.dumps(message, sort_keys=True)
        return hashlib.sha256(message_str.encode()).digest()
    
    def log_to_blockchain(self, message):
        """Log message hash to blockchain"""
        try:
            # Compute message hash
            message_hash = self.compute_hash(message)
            
            # Build transaction
            nonce = self.w3.eth.get_transaction_count(self.account.address)
            
            transaction = self.contract.functions.logMessage(
                message_hash,
                message['sensor_id']
            ).build_transaction({
                'from': self.account.address,
                'nonce': nonce,
                'gas': 200000,
                'gasPrice': self.w3.eth.gas_price
            })
            
            # Sign and send
            signed_txn = self.account.sign_transaction(transaction)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            
            print(f"⏳ Transaction sent: {tx_hash.hex()}")
            
            # Wait for confirmation
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
            
            if receipt['status'] == 1:
                log_id = self.contract.functions.getTotalLogs().call() - 1
                print(f"✅ Logged to blockchain! Log ID: {log_id}")
                print(f"🔗 View: https://sepolia.etherscan.io/tx/{tx_hash.hex()}\n")
                return log_id
            else:
                print(f"❌ Transaction failed\n")
                return None
                
        except Exception as e:
            print(f"❌ Error logging to blockchain: {e}\n")
            return None

def main():
    """Read sensor data and log to blockchain"""
    print("=" * 60)
    print("🔗 BLOCKCHAIN LOGGER")
    print("=" * 60 + "\n")
    
    # Initialize logger
    logger = BlockchainLogger()
    
    # Read sensor data
    data_file = "../iot/sensor_data.jsonl"
    
    if not os.path.exists(data_file):
        print(f"❌ {data_file} not found!")
        print("💡 Run 'python iot/sensor.py' first to generate data")
        return
    
    with open(data_file, 'r') as f:
        lines = f.readlines()
    
    print(f"📁 Found {len(lines)} sensor readings")
    print("⚠️  This will cost gas - logging every 5th reading to save ETH\n")
    
    logged_count = 0
    
    for i, line in enumerate(lines):
        message = json.loads(line.strip())
        
        # Log every 5th message to save gas
        if i % 5 == 0:
            print(f"[{i+1}/{len(lines)}] Logging reading {message['sequence']}...")
            print(f"   Pressure: {message['pressure']} PSI")
            
            log_id = logger.log_to_blockchain(message)
            if log_id is not None:
                logged_count += 1
        else:
            print(f"[{i+1}/{len(lines)}] Skipping (saving gas)...")
    
    print("=" * 60)
    print(f"✅ Complete! Logged {logged_count} messages to blockchain")
    print("=" * 60)

if __name__ == "__main__":
    main()