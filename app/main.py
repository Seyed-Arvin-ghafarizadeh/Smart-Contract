"""Streamlit UI for AI DeFi Auditor Agent."""

import streamlit as st
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag_engine import RAGEngine
from src.blockchain_api import EtherscanFreeAPI
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="AI DeFi Auditor & Advisor",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
    }
    .report-section {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_rag_engine():
    """Load RAG engine (cached)."""
    try:
        return RAGEngine()
    except Exception as e:
        st.error(f"Failed to initialize RAG engine: {e}")
        st.info("Make sure you have:")
        st.info("1. Created the vector store (run build_vector_store.py)")
        st.info("2. Set DEEPSEEK_API_KEY in your .env file")
        return None


def fetch_contract_from_address(address: str):
    """
    Fetch contract source code from address.
    
    Args:
        address: Contract address
        
    Returns:
        Tuple of (success, source_code or error_message)
    """
    try:
        etherscan = EtherscanFreeAPI()
        contract_info = etherscan.get_contract_source_code(address)
        
        if contract_info and contract_info.get("source_code"):
            return True, contract_info["source_code"]
        else:
            return False, "Contract source code not verified on Etherscan or address not found."
    except Exception as e:
        return False, f"Error fetching contract: {str(e)}"


def main():
    """Main Streamlit app."""
    # Header
    st.markdown('<p class="main-header">🔍 AI Smart Contract / DeFi Auditor & Advisor</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        analysis_type = st.selectbox(
            "Analysis Type",
            ["Contract Audit", "Code Optimization", "DeFi Protocol Evaluation", "General Question"]
        )
        
        top_k = st.slider("Number of documents to retrieve", 3, 10, 5)
        
        st.divider()
        
        st.header("ℹ️ About")
        st.info("""
        This AI agent analyzes smart contracts and DeFi protocols using:
        - RAG (Retrieval-Augmented Generation)
        - DeepSeek LLM
        - On-chain data integration
        - Best practices knowledge base
        """)
        
        st.divider()
        
        if st.button("🔄 Refresh Engine"):
            st.cache_resource.clear()
            st.rerun()
    
    # Load RAG engine
    rag_engine = load_rag_engine()
    if rag_engine is None:
        st.stop()
    
    # Update top_k if changed
    rag_engine.top_k = top_k
    
    # Main content area
    if analysis_type == "Contract Audit":
        st.header("📝 Smart Contract Audit")
        
        # Input method selection
        input_method = st.radio(
            "Input Method",
            ["Paste Code", "Fetch from Address"],
            horizontal=True
        )
        
        contract_code = ""
        contract_address = None
        
        if input_method == "Paste Code":
            contract_code = st.text_area(
                "Smart Contract Code",
                height=300,
                placeholder="Paste your Solidity contract code here...",
                help="Paste the complete smart contract code to analyze"
            )
        else:
            contract_address = st.text_input(
                "Contract Address",
                placeholder="0x...",
                help="Enter Ethereum contract address to fetch and analyze"
            )
            
            if contract_address:
                with st.spinner("Fetching contract from Etherscan..."):
                    success, result = fetch_contract_from_address(contract_address)
                    if success:
                        contract_code = result
                        st.success("Contract fetched successfully!")
                        st.code(contract_code[:500] + "..." if len(contract_code) > 500 else contract_code)
                    else:
                        st.error(result)
                        contract_code = ""
        
        # Analyze button
        if st.button("🔍 Analyze Contract", type="primary", use_container_width=True):
            if not contract_code:
                st.warning("Please provide contract code or fetch from address.")
            else:
                with st.spinner("Analyzing contract... This may take a moment."):
                    try:
                        result = rag_engine.analyze_contract(
                            contract_code,
                            contract_address=contract_address,
                            query_type="contract_audit"
                        )
                        
                        # Display results
                        st.success("Analysis complete!")
                        
                        # Report
                        st.markdown("### 📊 Audit Report")
                        st.markdown(result["report"])
                        
                        # Retrieved documents
                        with st.expander("📚 Retrieved Context Documents"):
                            for i, doc in enumerate(result["retrieved_docs"], 1):
                                st.markdown(f"**Document {i}** (Similarity: {doc['similarity']:.2%})")
                                st.markdown(f"*Source: {doc['source']}*")
                                st.text(doc["content"])
                                st.divider()
                        
                        # On-chain data
                        if result.get("on_chain_data"):
                            with st.expander("⛓️ On-Chain Data"):
                                st.text(result["on_chain_data"])
                        
                        # Export button
                        report_text = f"# Smart Contract Audit Report\n\n{result['report']}"
                        st.download_button(
                            "📥 Download Report",
                            report_text,
                            file_name="contract_audit_report.md",
                            mime="text/markdown"
                        )
                        
                    except Exception as e:
                        st.error(f"Error during analysis: {str(e)}")
                        logger.exception("Analysis error")
    
    elif analysis_type == "Code Optimization":
        st.header("⚡ Code Optimization")
        
        contract_code = st.text_area(
            "Smart Contract Code",
            height=300,
            placeholder="Paste your Solidity contract code here...",
            help="Paste the contract code you want to optimize"
        )
        
        if st.button("🔍 Optimize Code", type="primary", use_container_width=True):
            if not contract_code:
                st.warning("Please provide contract code.")
            else:
                with st.spinner("Analyzing code for optimization opportunities..."):
                    try:
                        result = rag_engine.analyze_contract(
                            contract_code,
                            query_type="code_optimization"
                        )
                        
                        st.success("Optimization analysis complete!")
                        st.markdown("### ⚡ Optimization Report")
                        st.markdown(result["report"])
                        
                        with st.expander("📚 Retrieved Context Documents"):
                            for i, doc in enumerate(result["retrieved_docs"], 1):
                                st.markdown(f"**Document {i}** (Similarity: {doc['similarity']:.2%})")
                                st.markdown(f"*Source: {doc['source']}*")
                                st.text(doc["content"])
                                st.divider()
                        
                    except Exception as e:
                        st.error(f"Error during optimization: {str(e)}")
    
    elif analysis_type == "DeFi Protocol Evaluation":
        st.header("🏦 DeFi Protocol Evaluation")
        
        protocol_query = st.text_area(
            "Protocol Query",
            height=150,
            placeholder="Describe the DeFi protocol you want to evaluate...",
            help="Ask about tokenomics, security, risks, or comparisons"
        )
        
        protocol_address = st.text_input(
            "Protocol Address (Optional)",
            placeholder="0x...",
            help="Enter protocol contract address for on-chain data"
        )
        
        if st.button("🔍 Evaluate Protocol", type="primary", use_container_width=True):
            if not protocol_query:
                st.warning("Please provide a protocol query.")
            else:
                with st.spinner("Evaluating protocol... This may take a moment."):
                    try:
                        result = rag_engine.evaluate_defi_protocol(
                            protocol_query,
                            protocol_address=protocol_address if protocol_address else None
                        )
                        
                        st.success("Evaluation complete!")
                        st.markdown("### 📊 Protocol Evaluation Report")
                        st.markdown(result["report"])
                        
                        with st.expander("📚 Retrieved Context Documents"):
                            for i, doc in enumerate(result["retrieved_docs"], 1):
                                st.markdown(f"**Document {i}** (Similarity: {doc['similarity']:.2%})")
                                st.markdown(f"*Source: {doc['source']}*")
                                st.text(doc["content"])
                                st.divider()
                        
                        if result.get("on_chain_data"):
                            with st.expander("⛓️ On-Chain Data"):
                                st.text(result["on_chain_data"])
                        
                    except Exception as e:
                        st.error(f"Error during evaluation: {str(e)}")
    
    else:  # General Question
        st.header("❓ General Question")
        
        question = st.text_area(
            "Your Question",
            height=150,
            placeholder="Ask any question about smart contracts, DeFi, or blockchain...",
            help="Ask questions about Solidity, ERC standards, DeFi protocols, etc."
        )
        
        if st.button("🔍 Get Answer", type="primary", use_container_width=True):
            if not question:
                st.warning("Please enter a question.")
            else:
                with st.spinner("Searching knowledge base and generating answer..."):
                    try:
                        result = rag_engine.answer_question(question)
                        
                        st.success("Answer generated!")
                        st.markdown("### 💡 Answer")
                        st.markdown(result["answer"])
                        
                        with st.expander("📚 Retrieved Context Documents"):
                            for i, doc in enumerate(result["retrieved_docs"], 1):
                                st.markdown(f"**Document {i}** (Similarity: {doc['similarity']:.2%})")
                                st.markdown(f"*Source: {doc['source']}*")
                                st.text(doc["content"])
                                st.divider()
                        
                    except Exception as e:
                        st.error(f"Error generating answer: {str(e)}")
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>AI DeFi Auditor & Advisor Agent | Powered by RAG + DeepSeek LLM</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

