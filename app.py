import streamlit as st
import pandas as pd
from datetime import datetime
import os
import random
import string
import time
import json
import requests
from streamlit_lottie import st_lottie

# Create data dir early to prevent any issues
if not os.path.exists('ipfs_data'):
    os.makedirs('ipfs_data')

from backend.storage import MockIPFS
from backend.blockchain import Blockchain

# Initialize session state for our backend instances
if 'blockchain' not in st.session_state:
    st.session_state.blockchain = Blockchain()
if 'storage' not in st.session_state:
    st.session_state.storage = MockIPFS()
if 'username' not in st.session_state:
    st.session_state.username = ""

# --- Helper Functions ---
def load_lottieurl(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

# Load a success animation
success_lottie = load_lottieurl("https://lottie.host/80dc3eeb-15e8-4228-a37a-42845c4fc219/Z6lJ8Gv6c3.json")

def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"

def format_time(timestamp):
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

def simulate_network_activity(num_actions):
    bots = ["Alice", "Bob", "Charlie", "Dave", "Eve"]
    file_types = ["image/png", "application/pdf", "text/plain", "video/mp4"]
    
    for i in range(num_actions):
        bot = random.choice(bots)
        
        # 70% chance to upload a file, 30% chance to just mine empty block
        if random.random() < 0.7:
             # Create random dummy file
             size = random.randint(1024, 5 * 1024 * 1024) # 1KB to 5MB
             random_data = ''.join(random.choices(string.ascii_letters + string.digits, k=size)).encode()
             filename = f"simulated_file_{i}.txt"
             
             # Store in IPFS
             file_hash = st.session_state.storage.store_file(random_data)
             
             # Add to blockchain
             st.session_state.blockchain.new_transaction(
                 sender=bot,
                 filename=filename,
                 file_hash=file_hash,
                 file_type=random.choice(file_types),
                 size=size
             )
             
        # Always mine after a transaction or randomly
        last_block = st.session_state.blockchain.last_block
        proof = st.session_state.blockchain.proof_of_work(last_block)
        
        # Reward the bot
        st.session_state.blockchain.new_transaction(
            sender=bot,
            filename="MINING REWARD",
            file_hash="0x0000000000000000000000000000000000",
            file_type="coinbase",
            size=0,
            is_coinbase=True
        )
        
        previous_hash = st.session_state.blockchain.hash(last_block)
        st.session_state.blockchain.new_block(proof, previous_hash)

# --- App Layout ---
st.set_page_config(page_title="Decentralized Drive", page_icon="🔗", layout="wide")

st.title("🔗 Decentralized Google Drive")
st.markdown("A project demonstrating content-addressable storage (like IPFS) combined with an immutable custom blockchain.")

# Sidebar for Authentication and Navigation
with st.sidebar:
    st.header("👤 User Account")
    username_input = st.text_input("Enter your username:", value=st.session_state.username)
    if username_input:
        st.session_state.username = username_input
        
    st.divider()
    
    st.header("🧭 Navigation")
    page = st.radio("Go to:", ["💾 My Drive (View Files)", "⬆️ Upload File", "💰 Token Wallet", "⛓️ Blockchain Explorer"])
    
if not st.session_state.username:
    st.warning("Please enter a username in the sidebar to continue.")
    st.stop()
    
# Always fetch current balance for pages that need it
current_balance = st.session_state.blockchain.get_balance(st.session_state.username)

    
# --- Upload Page ---
if page == "⬆️ Upload File":
    st.header("Upload File to Decentralized Network")
    
    uploaded_file = st.file_uploader("Choose a file")
    
    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_name = uploaded_file.name
        file_type = uploaded_file.type
        file_size = uploaded_file.size
        
        st.write(f"**Filename:** {file_name}")
        st.write(f"**Size:** {format_size(file_size)}")
        
        # Consistent cost calculation
        mb_size = file_size / (1024 * 1024)
        cost = 1.0 + (0.5 * int(mb_size))
        st.info(f"Uploading this file will cost **{cost:.2f} DVT**.")
        
        if current_balance < cost:
            st.error("Insufficient DVT balance to upload this file. Mine blocks to earn more!")
        else:
            if st.button("Upload & Mine to Blockchain", type="primary"):
                with st.spinner("Step 1: Uploading to content-addressable storage (IPFS mock)..."):
                    # 1. Store in IPFS
                    file_hash = st.session_state.storage.store_file(file_bytes)
                    st.success(f"File stored with hash: `{file_hash}`")
                    
                with st.spinner("Step 2: Creating block transaction..."):
                    # 2. Add transaction to blockchain
                    st.session_state.blockchain.new_transaction(
                        sender=st.session_state.username,
                        filename=file_name,
                        file_hash=file_hash,
                        file_type=file_type,
                        size=file_size
                    )
                    
                with st.spinner("Step 3: Mining new block (Proof of Work)..."):
                    # 3. Mine the block
                    last_block = st.session_state.blockchain.last_block
                    proof = st.session_state.blockchain.proof_of_work(last_block)
                    
                    # Reward the miner with a Coinbase transaction
                    st.session_state.blockchain.new_transaction(
                        sender=st.session_state.username,
                        filename="MINING REWARD",
                        file_hash="0x0000000000000000000000000000000000",
                        file_type="coinbase",
                        size=0,
                        is_coinbase=True
                    )
                    
                    previous_hash = st.session_state.blockchain.hash(last_block)
                    block = st.session_state.blockchain.new_block(proof, previous_hash)
                    
                st.success(f"✅ Success! Transaction included in Block #{block['index']}. You earned a 50 DVT mining reward!")
                
                # Show professional animation instead of balloons
                if success_lottie:
                    st_lottie(success_lottie, height=200, key=f"success_{time.time()}")
                    time.sleep(2.5) # Let animation play
                    st.rerun()
                else:
                    st.balloons()
                    st.rerun()

# --- My Drive Page ---
elif page == "💾 My Drive (View Files)":
    st.header(f"My Drive - {st.session_state.username}")
    
    user_files = st.session_state.blockchain.get_user_files(st.session_state.username)
    
    if not user_files:
        st.info("You haven't uploaded any files yet. Go to the 'Upload File' tab to get started.")
    else:
        # Display as a table/gallery
        cols = st.columns(3)
        for i, file_tx in enumerate(user_files):
            with cols[i % 3]:
                # Card-like container
                with st.container(border=True):
                    st.subheader(f"📄 {file_tx['filename']}")
                    st.caption(f"**Type:** {file_tx['file_type']}")
                    st.caption(f"**Size:** {format_size(file_tx['size'])}")
                    st.caption(f"**Uploaded:** {format_time(file_tx['timestamp'])}")
                    st.caption(f"**IPFS Hash:** `{file_tx['file_hash'][:10]}...{file_tx['file_hash'][-10:]}`")
                    
                    file_data = st.session_state.storage.retrieve_file(file_tx['file_hash'])
                    
                    if file_data is not None:
                        st.download_button(
                            label="⬇️ Download File",
                            data=file_data,
                            file_name=file_tx['filename'],
                            mime=file_tx['file_type'],
                            key=f"dl_{file_tx['file_hash']}_{i}"
                        )
                    else:
                        st.error("File data missing from network!")

# --- Blockchain Explorer Page ---
elif page == "⛓️ Blockchain Explorer":
    st.header("Blockchain Network Ledger")
    st.markdown("Inspect the raw immutable ledger to verify data integrity.")
    
    chain = st.session_state.blockchain.chain
    
    # Display blockchain stats top metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Blocks", len(chain))
    total_txs = sum(len(block['transactions']) for block in chain)
    col2.metric("Total Transactions", total_txs)
    col3.metric("Consensus Alg", "Proof of Work")
    
    st.divider()
    
    st.subheader("Simulate Network Activity")
    st.markdown("Generate fake activity from other users on the network to populate the blockchain.")
    sim_count = st.slider("Number of simulated actions", min_value=1, max_value=20, value=5)
    if st.button("🚀 Run Simulation"):
        with st.spinner("Simulating network activity..."):
            simulate_network_activity(sim_count)
        st.success(f"Generated {sim_count} new blocks from peers!")
        st.rerun()

    st.divider()
    
    # Render blocks in reverse order (newest first)
    for block in reversed(chain):
        with st.expander(f"Block #{block['index']} (Hash: {st.session_state.blockchain.hash(block)[:10]}...)", expanded=(block['index'] == len(chain))):
            st.markdown(f"**Timestamp:** {format_time(block['timestamp'])}")
            st.markdown(f"**Proof of Work:** `{block['proof']}`")
            st.markdown(f"**Previous Hash:** `{block['previous_hash']}`")
            
            if len(block['transactions']) == 0:
                st.info("No transactions (Genesis Block)")
            else:
                st.markdown("**Transactions:**")
                df = pd.DataFrame(block['transactions'])
                # Format timestamp for display
                df['timestamp'] = df['timestamp'].apply(format_time)
                # Display dataframe without modifying the state
                st.dataframe(df, use_container_width=True)

# --- Token Wallet Page ---
elif page == "💰 Token Wallet":
    st.header(f"💰 DVT Wallet - {st.session_state.username}")
    st.markdown("DriveToken (`DVT`) is the utility token for this network. It costs DVT to upload files, and you earn DVT by mining blocks.")
    
    st.metric("Current Balance", f"{current_balance:.2f} DVT")
    
    st.subheader("Transaction History")
    
    history = []
    # Add initial bonus
    history.append({
        'type': 'Initial Grant',
        'amount': '+100.00',
        'file': 'N/A',
        'timestamp': 'Genesis'
    })
    
    for block in st.session_state.blockchain.chain:
        for tx in block['transactions']:
            if tx['sender'] == st.session_state.username:
                if tx.get('is_coinbase', False):
                    history.append({
                        'type': 'Mining Reward',
                        'amount': '+50.00',
                        'file': 'MINING REWARD',
                        'timestamp': format_time(tx['timestamp'])
                    })
                else:
                    mb_size = tx['size'] / (1024 * 1024)
                    cost = 1.0 + (0.5 * int(mb_size))
                    history.append({
                        'type': 'File Upload',
                        'amount': f"-{cost:.2f}",
                        'file': tx['filename'],
                        'timestamp': format_time(tx['timestamp'])
                    })
                    
    df_history = pd.DataFrame(history)
    st.dataframe(df_history, use_container_width=True)
