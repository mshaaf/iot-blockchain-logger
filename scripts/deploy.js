const hre = require("hardhat");

async function main() {
  console.log("Deploying MessageLogger contract...");
  
  const MessageLogger = await hre.ethers.getContractFactory("MessageLogger");
  const logger = await MessageLogger.deploy();
  
  await logger.waitForDeployment();
  
  const address = await logger.getAddress();
  
  console.log("\n✅ Contract deployed successfully!");
  console.log("📍 Contract address:", address);
  console.log("\n⚠️  IMPORTANT: Copy this address to your .env file:");
  console.log(`CONTRACT_ADDRESS=${address}`);
  console.log("\n🔗 View on Etherscan:");
  console.log(`https://sepolia.etherscan.io/address/${address}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });