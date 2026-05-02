#!/usr/bin/env python3
"""
IoT Sensor Simulator
Generates realistic sensor readings with HMAC signatures
"""

import json
import time
import hmac
import hashlib
import random
from datetime import datetime

class IoTSensor:
    def __init__(self, sensor_id, secret_key="super_secret_key_123"):
        self.sensor_id = sensor_id
        self.secret_key = secret_key
        self.sequence = 0
        self.base_pressure = 45.0
        
    def generate_reading(self, scenario="normal"):
        """Generate sensor reading based on scenario"""
        timestamp = int(time.time())
        
        if scenario == "normal":
            pressure = self.base_pressure + random.uniform(-5, 5)
        elif scenario == "spike":
            pressure = self.base_pressure + random.uniform(20, 30)
        elif scenario == "anomaly":
            pressure = self.base_pressure + random.uniform(10, 15)
        else:
            pressure = self.base_pressure
            
        reading = {
            "sensor_id": self.sensor_id,
            "pressure": round(pressure, 2),
            "temperature": round(20 + random.uniform(-2, 3), 1),
            "timestamp": timestamp,
            "sequence": self.sequence
        }
        
        # Generate HMAC signature
        message_str = json.dumps(reading, sort_keys=True)
        signature = hmac.new(
            self.secret_key.encode(),
            message_str.encode(),
            hashlib.sha256
        ).hexdigest()
        
        reading["hmac"] = signature
        self.sequence += 1
        
        return reading
    
    def save_to_file(self, reading, filename="sensor_data.jsonl"):
        """Save reading to file (one JSON per line)"""
        with open(filename, "a") as f:
            f.write(json.dumps(reading) + "\n")

def run_simulation(num_readings=50, interval=2):
    """Run sensor simulation"""
    sensor = IoTSensor("pressure_sensor_001")
    
    print(f"🚀 Starting sensor simulation...")
    print(f"📊 Generating {num_readings} readings (interval: {interval}s)")
    print("-" * 60)
    
    for i in range(num_readings):
        # 90% normal, 5% anomaly, 5% spike
        rand = random.random()
        if rand < 0.90:
            scenario = "normal"
            icon = "✅"
        elif rand < 0.95:
            scenario = "anomaly"
            icon = "⚠️"
        else:
            scenario = "spike"
            icon = "🚨"
        
        reading = sensor.generate_reading(scenario)
        sensor.save_to_file(reading)
        
        print(f"{icon} [{i+1}/{num_readings}] Pressure: {reading['pressure']} PSI | "
              f"Temp: {reading['temperature']}°C | Scenario: {scenario}")
        
        time.sleep(interval)
    
    print("-" * 60)
    print(f"✅ Simulation complete! Data saved to sensor_data.jsonl")
    print(f"📁 Generated {num_readings} readings")

if __name__ == "__main__":
    import sys
    
    # Quick mode: 20 readings, 1 second interval
    if len(sys.argv) > 1 and sys.argv[1] == "quick":
        run_simulation(num_readings=20, interval=1)
    else:
        # Normal mode: 50 readings, 2 second interval
        run_simulation(num_readings=50, interval=2)