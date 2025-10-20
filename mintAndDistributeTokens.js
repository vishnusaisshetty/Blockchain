// Mint additional 500 tokens
const mintTx = await new TokenMintTransaction()
  .setTokenId(tokenId)
  .setAmount(500)
  .freezeWith(client)
  .sign(treasuryKey);

const mintSubmit = await mintTx.execute(client);
await mintSubmit.getReceipt(client);
console.log("Minted 500 new tokens.");

// Distribute to multiple accounts
const recipients = [
  { id: recipientId, amount: 100 },
  { id: AccountId.fromString("0.0.3456"), amount: 200 }
];

let distributeTx = new TransferTransaction();
for (let r of recipients) {
  distributeTx.addTokenTransfer(tokenId, treasuryId, -r.amount);
  distributeTx.addTokenTransfer(tokenId, r.id, r.amount);
}
distributeTx.freezeWith(client).sign(treasuryKey);

let distributeSubmit = await distributeTx.execute(client);
await distributeSubmit.getReceipt(client);
console.log("Tokens distributed successfully!");
