# Decentralized Google Drive: Blockchain Technology Overview

This project is a decentralized file storage application (a "Decentralized Google Drive") that demonstrates the integration of **Content-Addressable Storage** (inspired by IPFS) and an **Immutable Custom Blockchain**.

Instead of relying on a central database to keep track of files, this application uses a custom-built blockchain to ledger file metadata and ownership, while storing the actual file payloads in a mock IPFS system.

Below is a step-by-step explanation of the blockchain technologies and concepts implemented in this application.

## 1. Custom Blockchain Architecture

The core of the system is a custom blockchain built from scratch in Python (`backend/blockchain.py`).

*   **Blocks**: The blockchain is a chronological sequence of blocks. Each block contains:
    *   **Index**: The block's position in the chain.
    *   **Timestamp**: The exact time the block was created.
    *   **Transactions**: A list of data payloads (file uploads or mining rewards) included in the block.
    *   **Proof**: The nonce value successfully calculated during the mining process.
    *   **Previous Hash**: The SHA-256 hash of the preceding block, creating a secure cryptographic chain.
*   **Genesis Block**: The first block in the chain is hardcoded and generated automatically when the blockchain is initialized.
*   **Immutability**: Since every block contains the hash of the previous block, any alteration to a historical block would invalidate its hash and break all subsequent blocks. This ensures the ledger is immutable.

## 2. Content-Addressable Storage (Mock IPFS)

Storing large files directly on a blockchain is highly inefficient and expensive. To solve this, the project uses an off-chain storage mechanism (`backend/storage.py`) that mimics the **InterPlanetary File System (IPFS)**.

*   **Hashing**: When a user uploads a file, the file's binary data is hashed using the SHA-256 algorithm.
*   **Storage**: The file is saved in a local directory (`ipfs_data`) using its hash as the filename.
*   **Reference**: Instead of storing the whole file on the blockchain, only the **file hash** is recorded. This hash acts as a unique, unforgeable pointer to the file. If the file content changes even slightly, the hash changes, ensuring data integrity.

## 3. Transactions & Data Ledgering

Transactions in this network don't just transfer coins; they ledger file ownership and metadata.

*   When a file is uploaded, a transaction is created containing:
    *   `sender`: The username of the uploader.
    *   `filename`: The original name of the file.
    *   `file_hash`: The pointer to the file in the mock IPFS.
    *   `file_type` & `size`: Metadata for UI rendering.
*   This transaction is placed into a pool of unconfirmed transactions until it is "mined" into a block.
*   To retrieve files, the system simply scans the blockchain for all transactions where the `sender` matches the current user.

## 4. Consensus Mechanism: Proof of Work (PoW)

To secure the network and finalize blocks, the blockchain uses a **Proof of Work (PoW)** consensus algorithm, similar to early Bitcoin.

*   **The Mining Challenge**: To mine a new block, the system must find a specific number (the "proof" or "nonce"). When this new proof is hashed together with the previous block's proof and previous block's hash, the resulting SHA-256 hash must start with four leading zeroes (e.g., `0000a45...`).
*   **Computational Work**: Finding this hash requires brute-force computational effort (guessing repeatedly until a matching hash is found).
*   **Validation**: Once the correct proof is found, the block is considered mathematically valid and appended to the chain.

## 5. Tokenomics: DriveToken (DVT)

The network features a built-in cryptocurrency called **DriveToken (DVT)** to incentivize network participation and prevent spam.

*   **Initial Balance**: Every new user starts with a testing balance of 100 DVT.
*   **File Upload Utility**: Storing data on the decentralized network costs tokens. The app calculates a dynamic fee based on file size: `Cost = 1.0 DVT + 0.5 DVT per MB`.
*   **Mining Rewards (Coinbase):** To encourage users to secure the network by performing Proof of Work, successful miners are rewarded with **50 DVT**. This is issued as a special "Coinbase" transaction (`is_coinbase=True`) with no sender, representing newly minted tokens.

## Step-by-Step User Flow

1.  **Upload**: User selects a file in the Streamlit UI.
2.  **IPFS Storage**: The file payload is passed to the Mock IPFS layer, hashed (SHA-256), and saved to disk. The hash is returned.
3.  **Transaction Creation**: A new transaction is bundled containing the user's ID, file metadata, and the IPFS file hash.
4.  **Mining**: The app starts calculating the Proof of Work to mine a new block.
5.  **Block Minting & Reward**: Once PoW is solved, the transaction (along with a 50 DVT reward transaction) is packaged into a new block.
6.  **Ledger Update**: The block is appended to the chain. The user's DVT balance is decreased by the file size cost and increased by the 50 DVT mining reward.
