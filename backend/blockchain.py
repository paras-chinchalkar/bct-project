import hashlib
import json
from time import time

class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_transactions = []
        
        # Create the genesis block
        self.new_block(previous_hash='1', proof=100)
        
    def new_block(self, proof, previous_hash=None):
        """
        Create a new Block in the Blockchain
        :param proof: The proof given by the Proof of Work algorithm
        :param previous_hash: Hash of previous Block
        :return: New Block
        """
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'transactions': self.current_transactions,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }
        
        # Reset the current list of transactions
        self.current_transactions = []
        
        self.chain.append(block)
        return block
        
    def new_transaction(self, sender, filename, file_hash, file_type, size, is_coinbase=False):
        """
        Creates a new transaction to go into the next mined Block
        :param sender: Address of the Sender (User public key or username)
        :param filename: Original name of the file
        :param file_hash: Hash returned by MockIPFS
        :param file_type: MIME type of the file
        :param size: Size in bytes
        :param is_coinbase: Is this a reward transaction for mining?
        :return: The index of the Block that will hold this transaction
        """
        self.current_transactions.append({
            'sender': sender,
            'filename': filename,
            'file_hash': file_hash,
            'file_type': file_type,
            'size': size,
            'is_coinbase': is_coinbase,
            'timestamp': time()
        })
        
        return self.last_block['index'] + 1
        
    @property
    def last_block(self):
        return self.chain[-1]
        
    @staticmethod
    def hash(block):
        """
        Creates a SHA-256 hash of a Block
        :param block: Block
        """
        # We must make sure that the Dictionary is Ordered, or we'll have inconsistent hashes
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()
        
    def proof_of_work(self, last_block):
        """
        Simple Proof of Work Algorithm:
         - Find a number p' such that hash(pp') contains leading 4 zeroes
         - Where p is the previous proof, and p' is the new proof
        """
        last_proof = last_block['proof']
        last_hash = self.hash(last_block)
        
        proof = 0
        while self.valid_proof(last_proof, proof, last_hash) is False:
            proof += 1
            
        return proof

    @staticmethod
    def valid_proof(last_proof, proof, last_hash):
        """
        Validates the Proof
        :param last_proof: Previous Proof
        :param proof: Current Proof
        :param last_hash: The hash of the Previous Block
        :return: True if correct, False if not.
        """
        guess = f'{last_proof}{proof}{last_hash}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest()
        return guess_hash[:4] == "0000"
        
    def get_user_files(self, username):
        """
        Scans the blockchain for all files belonging to a specific user
        """
        files = []
        for block in self.chain:
            for tx in block['transactions']:
                if tx.get('is_coinbase', False):
                    continue
                if tx['sender'] == username:
                    files.append(tx)
        return files

    def get_balance(self, username):
        """
        Calculates the DriveToken (DVT) balance for a user.
        - +50 DVT for mining a block (Coinbase transaction)
        - -1 DVT per MB for uploading a file (minimum 1 DVT)
        """
        # Starting bonus for testing
        balance = 100.0  
        
        for block in self.chain:
            for tx in block['transactions']:
                if tx['sender'] == username:
                    if tx.get('is_coinbase', False):
                        # Reward for mining
                        balance += 50.0
                    else:
                        # Cost for uploading: 1 base + 0.5 per MB
                        mb_size = tx['size'] / (1024 * 1024)
                        cost = 1.0 + (0.5 * int(mb_size))
                        balance -= cost
                        
        # Include unmined transactions
        for tx in self.current_transactions:
            if tx['sender'] == username:
                if not tx.get('is_coinbase', False):
                    mb_size = tx['size'] / (1024 * 1024)
                    cost = 1.0 + (0.5 * int(mb_size))
                    balance -= cost
                        
        return balance
