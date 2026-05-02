// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract MessageLogger {
    struct Log {
        bytes32 messageHash;
        uint256 timestamp;
        address device;
        string sensorId;
    }
    
    Log[] public logs;
    mapping(address => uint256[]) public deviceLogs;
    
    event MessageLogged(
        uint256 indexed logId,
        address indexed device,
        bytes32 messageHash,
        string sensorId,
        uint256 timestamp
    );
    
    function logMessage(bytes32 _messageHash, string memory _sensorId) 
        public 
        returns (uint256) 
    {
        uint256 logId = logs.length;
        
        logs.push(Log({
            messageHash: _messageHash,
            timestamp: block.timestamp,
            device: msg.sender,
            sensorId: _sensorId
        }));
        
        deviceLogs[msg.sender].push(logId);
        
        emit MessageLogged(
            logId, 
            msg.sender, 
            _messageHash, 
            _sensorId, 
            block.timestamp
        );
        
        return logId;
    }
    
    function verifyMessage(uint256 _logId, bytes32 _messageHash) 
        public 
        view 
        returns (bool) 
    {
        require(_logId < logs.length, "Log does not exist");
        return logs[_logId].messageHash == _messageHash;
    }
    
    function getLog(uint256 _logId) 
        public 
        view 
        returns (Log memory) 
    {
        require(_logId < logs.length, "Log does not exist");
        return logs[_logId];
    }
    
    function getTotalLogs() public view returns (uint256) {
        return logs.length;
    }
    
    function getDeviceLogs(address _device) 
        public 
        view 
        returns (uint256[] memory) 
    {
        return deviceLogs[_device];
    }
}