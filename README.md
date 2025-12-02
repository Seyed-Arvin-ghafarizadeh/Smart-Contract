# AI Smart Contract / DeFi Auditor & Advisor Agent

An intelligent AI agent that analyzes smart contracts and DeFi protocols using Retrieval-Augmented Generation (RAG), providing security audits, vulnerability assessments, and actionable recommendations.

## 🎯 Features

- **Smart Contract Auditing**: Analyze Solidity/Vyper contracts for vulnerabilities and best practices
- **DeFi Protocol Evaluation**: Evaluate tokenomics, security, and risk factors
- **Code Optimization**: Get gas optimization and code quality suggestions
- **RAG-Powered**: Grounded in real documentation, ERC standards, and best practices
- **On-Chain Data Integration**: Fetch contract data using **The Graph Protocol** (free), Etherscan free tier, and direct RPC calls
- **Interactive UI**: Streamlit-based web interface for easy interaction

## 🏗️ Architecture

```
User Input (Contract Code / Query)
        ↓
Document Retriever (ChromaDB Vector Store)
        ↓
Top-k Relevant Documents
        ↓
RAG Pipeline (DeepSeek LLM)
        ↓
Optional: Web3 API Integration
        ↓
AI Output (Audit Report / Recommendations)
```

## 📋 Prerequisites

- Python 3.8+
- DeepSeek API key ([Get one here](https://platform.deepseek.com/))
- **No payment required** for blockchain data - uses free APIs:
  - **The Graph Protocol** (free, no API key needed!)
  - Etherscan free tier (optional)
  - Free RPC endpoints (Infura/Alchemy free tiers)

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd ai-defi-auditor

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the project root:

```env
# Required
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1

# FREE API Options (No payment required!)
# The Graph Protocol - Works automatically, no API key needed!
# Free RPC endpoints (choose one):
# INFURA_API_KEY=your_infura_api_key_here  # 100k requests/day free
# ALCHEMY_API_KEY=your_alchemy_api_key_here  # 300M compute units/month free
# ETHERSCAN_API_KEY=your_etherscan_api_key_here  # 5 calls/sec, 100k/day free
```

### 3. Build Knowledge Base

Add your documentation files to `data/raw_docs/`:
- Solidity documentation
- ERC standards (ERC-20, ERC-721, ERC-1155, etc.)
- OpenZeppelin guides
- DeFi protocol documentation
- Security best practices guides
- Sample audit reports

Then preprocess and build the vector store:

```bash
# Preprocess documents
python src/preprocess.py --input data/raw_docs --output data/clean

# Build vector store
python src/build_vector_store.py --input data/clean/processed_chunks.json
```

### 4. Run the Application

```bash
streamlit run app/main.py
```

The application will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
ai-defi-auditor/
│
├── data/
│   ├── raw_docs/          # Source documentation (PDF, MD, HTML, TXT)
│   └── clean/             # Preprocessed, chunked documents
│
├── vector_store/           # ChromaDB vector store (auto-generated)
│
├── src/
│   ├── preprocess.py       # Document preprocessing and chunking
│   ├── build_vector_store.py # Vector store creation
│   ├── retriever.py        # Document retrieval from vector store
│   ├── prompt_templates.py # RAG prompt templates
│   ├── llm_deepseek.py     # DeepSeek LLM integration
│   ├── rag_engine.py       # Main RAG orchestrator
│   └── blockchain_api.py   # Web3 API integration
│
├── app/
│   └── main.py            # Streamlit UI
│
├── evaluation/
│   ├── test_queries.json   # Test cases
│   └── run_tests.py        # Evaluation script
│
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

## 🔧 Usage

### Command Line

#### Preprocess Documents
```bash
python src/preprocess.py --input data/raw_docs --output data/clean --chunk-size 600 --chunk-overlap 100
```

#### Build Vector Store
```bash
python src/build_vector_store.py --input data/clean/processed_chunks.json --collection defi_auditor_docs --model all-MiniLM-L6-v2
```

#### Run Evaluation
```bash
python evaluation/run_tests.py --test-file evaluation/test_queries.json --output evaluation/results.json
```

### Web Interface

1. **Contract Audit**: Paste contract code or fetch from address
2. **Code Optimization**: Get optimization suggestions
3. **DeFi Protocol Evaluation**: Analyze DeFi protocols
4. **General Questions**: Ask questions about smart contracts and DeFi

## 🧪 Evaluation

Run the evaluation suite to test the RAG engine:

```bash
python evaluation/run_tests.py
```

The evaluation tests:
- Contract vulnerability detection
- DeFi protocol analysis
- General knowledge questions

## 🔑 API Keys & Free Alternatives

### DeepSeek API (Required)
1. Sign up at [DeepSeek Platform](https://platform.deepseek.com/)
2. Get your API key from the dashboard
3. Add to `.env` as `DEEPSEEK_API_KEY`

### The Graph Protocol (FREE - No API Key Required!)
**The Graph Protocol provides free indexed blockchain data via GraphQL.**
- ✅ **Completely free** - No API key needed
- ✅ **Pre-built subgraphs** for Uniswap, Aave, Compound, and more
- ✅ **Better DeFi data** - Indexed protocol data, faster than direct RPC
- ✅ **Works out of the box** - No configuration needed

The system automatically uses The Graph for:
- Uniswap V2/V3 pool data (liquidity, volume, reserves)
- Aave market data (interest rates, utilization, reserves)
- Token transfer history
- DeFi protocol analytics

**Documentation**: [The Graph Docs](https://thegraph.com/docs/)

### Free RPC Endpoints (Optional but Recommended)
Choose one or more for better reliability:

**Infura Free Tier** (100k requests/day):
1. Sign up at [Infura](https://infura.io/)
2. Create a project and get API key
3. Add to `.env` as `INFURA_API_KEY`

**Alchemy Free Tier** (300M compute units/month):
1. Sign up at [Alchemy](https://www.alchemy.com/)
2. Create an app and get API key
3. Add to `.env` as `ALCHEMY_API_KEY`

**Public RPC** (Fallback):
- System automatically uses public nodes if no API keys provided
- Rate-limited but works for basic queries

### Etherscan Free Tier (Optional)
1. Sign up at [Etherscan](https://etherscan.io/)
2. Create API key from [API-KEYs page](https://etherscan.io/apis)
3. Add to `.env` as `ETHERSCAN_API_KEY`
4. Free tier: 5 calls/sec, 100k calls/day
5. Works without API key for some endpoints, but better with free key

## 🛠️ Technology Stack

- **LLM**: DeepSeek (OpenAI-compatible API)
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **Vector Store**: ChromaDB
- **UI**: Streamlit
- **Web3 APIs**:
  - **The Graph Protocol** (Free GraphQL API for DeFi data)
  - Web3.py (Direct RPC calls)
  - Etherscan Free Tier (Contract source code)
  - Blockscout (Alternative block explorer)
- **Document Processing**: PyPDF, BeautifulSoup, Markdown

## 📚 Adding Documentation

To add new documentation to the knowledge base:

1. Place files in `data/raw_docs/` (supports PDF, Markdown, HTML, TXT)
2. Run preprocessing: `python src/preprocess.py`
3. Rebuild vector store: `python src/build_vector_store.py --clear`

## 🐛 Troubleshooting

### Vector Store Not Found
- Make sure you've run `build_vector_store.py` after preprocessing
- Check that `vector_store/` directory exists

### API Key Errors
- Verify `.env` file exists and contains `DEEPSEEK_API_KEY`
- Check API key is valid and has sufficient credits
- **Note**: The Graph Protocol works without any API key - it's completely free!
- For RPC endpoints, public nodes are used as fallback if no API keys provided

### Import Errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Verify you're using the correct Python environment

## 📝 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 📧 Support

For issues or questions, please open an issue on the project repository.

---

**Note**: This tool is for educational and advisory purposes. Always conduct professional security audits for production smart contracts.

