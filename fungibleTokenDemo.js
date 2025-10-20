import {
    Client,
    AccountId,
    PrivateKey,
    TokenCreateTransaction,
    TokenType,
    TokenSupplyType,
    TokenAssociateTransaction,
    TransferTransaction,
    Hbar,
    TokenMintTransaction,
    AccountBalanceQuery
  } from "@hashgraph/sdk";
  import dotenv from "dotenv";
  dotenv.config();
  
  // Configure client for testnet
  const operatorId = AccountId.fromString(process.env.OPERATOR_ID);
  const operatorKey = PrivateKey.fromString(process.env.OPERATOR_KEY);
  const client = Client.forTestnet().setOperator(operatorId, operatorKey);
  
  async function main() {
  
    // Treasury (owner) account
    const treasuryId = operatorId;
    const treasuryKey = operatorKey;
  
    // Recipient account (must already exist)
    const recipientId = AccountId.fromString(process.env.RECIPIENT_ID);
    const recipientKey = PrivateKey.fromString(process.env.RECIPIENT_KEY);
  
    // 1. Create fungible token
    let tokenCreateTx = await new TokenCreateTransaction()
      .setTokenName("MyToken")
      .setTokenSymbol("MTK")
      .setTokenType(TokenType.FungibleCommon)
      .setDecimals(2)
      .setInitialSupply(1000)              // 1,000 units (10.00 actual with 2 decimals)
      .setTreasuryAccountId(treasuryId)
      .setSupplyType(TokenSupplyType.Infinite)
      .setSupplyKey(treasuryKey)
      .freezeWith(client)
      .sign(treasuryKey);
  
    let tokenCreateSubmit = await tokenCreateTx.execute(client);
    let tokenCreateRx = await tokenCreateSubmit.getReceipt(client);
    let tokenId = tokenCreateRx.tokenId;
    console.log(`Token Created: MyToken (${tokenId})`);
  
    // 2. Associate recipient account
    let associateTx = await new TokenAssociateTransaction()
      .setAccountId(recipientId)
      .setTokenIds([tokenId])
      .freezeWith(client)
      .sign(recipientKey);
  
    let associateSubmit = await associateTx.execute(client);
    await associateSubmit.getReceipt(client);
    console.log(`Associated ${tokenId} with recipient account.`);
  
    // 3. Transfer tokens
    let transferTx = await new TransferTransaction()
      .addTokenTransfer(tokenId, treasuryId, -50)   // Treasury sends 50 tokens
      .addTokenTransfer(tokenId, recipientId, 50)   // Recipient receives 50 tokens
      .freezeWith(client)
      .sign(treasuryKey);
  
    let transferSubmit = await transferTx.execute(client);
    await transferSubmit.getReceipt(client);
  
    // Print balances
    const treasuryBalance = await new AccountBalanceQuery().setAccountId(treasuryId).execute(client);
    const recipientBalance = await new AccountBalanceQuery().setAccountId(recipientId).execute(client);
    console.log(`Treasury Balance: ${treasuryBalance.tokens.get(tokenId)} Recipient Balance: ${recipientBalance.tokens.get(tokenId)}`);
  }
  
  main();
  