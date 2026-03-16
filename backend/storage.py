import hashlib
import os

class MockIPFS:
    def __init__(self, data_dir='ipfs_data'):
        self.data_dir = data_dir
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
    def store_file(self, file_bytes):
        # Create hash
        file_hash = hashlib.sha256(file_bytes).hexdigest()
        
        # Save file using hash as name
        file_path = os.path.join(self.data_dir, file_hash)
        with open(file_path, 'wb') as f:
            f.write(file_bytes)
            
        return file_hash
        
    def retrieve_file(self, file_hash):
        file_path = os.path.join(self.data_dir, file_hash)
        if os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                return f.read()
        return None
