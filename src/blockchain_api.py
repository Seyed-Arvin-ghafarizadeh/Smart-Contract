"""Blockchain API integration for fetching on-chain data - Free alternatives including The Graph Protocol."""

import os
import json
import requests
from typing import Optional, Dict, List, Any
from dotenv import load_dotenv
import logging

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Web3 for direct RPC calls
try:
    from web3 import Web3
    from web3.middleware import geth_poa_middleware
except ImportError:
    Web3 = None
    logger.warning("Web3 not installed. Install with: pip install web3")


class GraphProtocolClient:
    """Client for The Graph Protocol GraphQL API (Free, no API key required)."""
    
    # Hosted service endpoints (free, no API key needed)
    SUBGRAPHS = {
        "uniswap_v2": "https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v2",
        "uniswap_v3": "https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3-ethereum",
        "aave_v2": "https://api.thegraph.com/subgraphs/name/aave/aave-v2-mainnet",
        "compound_v2": "https://api.thegraph.com/subgraphs/name/graphprotocol/compound-v2",
    }
    
    def __init__(self):
        """Initialize Graph Protocol client."""
        logger.info("Initialized Graph Protocol client (free, no API key required)")
    
    def execute_graphql_query(self, subgraph_url: str, query: str) -> Optional[Dict]:
        """
        Execute a GraphQL query against a subgraph.
        
        Args:
            subgraph_url: URL of the subgraph endpoint
            query: GraphQL query string
            
        Returns:
            Query result or None if error
        """
        try:
            response = requests.post(
                subgraph_url,
                json={"query": query},
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            response.raise_for_status()
            data = response.json()
            
            if "errors" in data:
                logger.error(f"GraphQL errors: {data['errors']}")
                return None
            
            return data.get("data")
        except Exception as e:
            logger.error(f"GraphQL query failed: {e}")
            return None
    
    def query_uniswap_v2_pool(self, pool_address: str) -> Optional[Dict]:
        """
        Query Uniswap V2 pool data.
        
        Args:
            pool_address: Uniswap V2 pair address
            
        Returns:
            Pool data dictionary
        """
        query = """
        {
            pair(id: "%s") {
                id
                token0 {
                    id
                    symbol
                    name
                    decimals
                }
                token1 {
                    id
                    symbol
                    name
                    decimals
                }
                reserve0
                reserve1
                totalSupply
                reserveUSD
                volumeUSD
                txCount
                createdAtTimestamp
            }
        }
        """ % pool_address.lower()
        
        data = self.execute_graphql_query(self.SUBGRAPHS["uniswap_v2"], query)
        if data and data.get("pair"):
            return data["pair"]
        return None
    
    def query_uniswap_v3_pool(self, pool_address: str) -> Optional[Dict]:
        """
        Query Uniswap V3 pool data.
        
        Args:
            pool_address: Uniswap V3 pool address
            
        Returns:
            Pool data dictionary
        """
        query = """
        {
            pool(id: "%s") {
                id
                token0 {
                    id
                    symbol
                    name
                    decimals
                }
                token1 {
                    id
                    symbol
                    name
                    decimals
                }
                liquidity
                sqrtPrice
                tick
                feeTier
                totalValueLockedUSD
                volumeUSD
                txCount
            }
        }
        """ % pool_address.lower()
        
        data = self.execute_graphql_query(self.SUBGRAPHS["uniswap_v3"], query)
        if data and data.get("pool"):
            return data["pool"]
        return None
    
    def query_aave_market(self, market_address: str) -> Optional[Dict]:
        """
        Query Aave V2 market data.
        
        Args:
            market_address: Aave market address
            
        Returns:
            Market data dictionary
        """
        query = """
        {
            market(id: "%s") {
                id
                name
                symbol
                underlyingAsset {
                    id
                    symbol
                }
                liquidityRate
                variableBorrowRate
                stableBorrowRate
                totalLiquidity
                totalBorrows
                totalDeposits
                utilizationRate
                reserveFactor
                aToken {
                    id
                }
            }
        }
        """ % market_address.lower()
        
        data = self.execute_graphql_query(self.SUBGRAPHS["aave_v2"], query)
        if data and data.get("market"):
            return data["market"]
        return None
    
    def query_token_transfers(self, token_address: str, limit: int = 10) -> List[Dict]:
        """
        Query token transfer history.
        
        Args:
            token_address: Token contract address
            limit: Number of transfers to retrieve
            
        Returns:
            List of transfer dictionaries
        """
        query = """
        {
            transfers(first: %d, where: {token: "%s"}, orderBy: timestamp, orderDirection: desc) {
                id
                from {
                    id
                }
                to {
                    id
                }
                value
                timestamp
                transaction {
                    id
                }
            }
        }
        """ % (limit, token_address.lower())
        
        # Try multiple subgraphs for token transfers
        for subgraph_name, subgraph_url in self.SUBGRAPHS.items():
            data = self.execute_graphql_query(subgraph_url, query)
            if data and data.get("transfers"):
                return data["transfers"]
        
        return []


class FreeRPCClient:
    """Free RPC client using public endpoints or free tier services."""
    
    def __init__(self, rpc_url: Optional[str] = None):
        """
        Initialize RPC client.
        
        Args:
            rpc_url: RPC endpoint URL (defaults to public or free tier)
        """
        if not Web3:
            self.w3 = None
            logger.warning("Web3 not available. Install with: pip install web3")
            return
        
        # Use provided URL or free tier endpoints
        if rpc_url:
            self.rpc_url = rpc_url
        elif os.getenv("INFURA_API_KEY"):
            # Infura free tier (100k requests/day)
            self.rpc_url = f"https://mainnet.infura.io/v3/{os.getenv('INFURA_API_KEY')}"
            logger.info("Using Infura free tier RPC")
        elif os.getenv("ALCHEMY_API_KEY"):
            # Alchemy free tier (300M compute units/month)
            self.rpc_url = f"https://eth-mainnet.g.alchemy.com/v2/{os.getenv('ALCHEMY_API_KEY')}"
            logger.info("Using Alchemy free tier RPC")
        else:
            # Public Ethereum node (rate-limited, but free)
            self.rpc_url = "https://eth.llamarpc.com"  # Public RPC
            logger.info("Using public RPC endpoint (rate-limited)")
        
        try:
            self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
            if not self.w3.is_connected():
                logger.warning("Failed to connect to RPC endpoint")
                self.w3 = None
            else:
                logger.info(f"Connected to RPC: {self.rpc_url}")
        except Exception as e:
            logger.error(f"RPC connection error: {e}")
            self.w3 = None
    
    def get_contract_bytecode(self, address: str) -> Optional[str]:
        """Get contract bytecode."""
        if not self.w3:
            return None
        try:
            code = self.w3.eth.get_code(Web3.to_checksum_address(address))
            return code.hex() if code else None
        except Exception as e:
            logger.error(f"Error fetching bytecode: {e}")
            return None
    
    def get_contract_info(self, address: str) -> Optional[Dict]:
        """Get basic contract information."""
        if not self.w3:
            return None
        
        try:
            checksum_address = Web3.to_checksum_address(address)
            bytecode = self.get_contract_bytecode(checksum_address)
            
            if not bytecode or bytecode == "0x":
                return {"is_contract": False, "address": address}
            
            # Get transaction count (nonce) to determine if it's a contract
            tx_count = self.w3.eth.get_transaction_count(checksum_address)
            
            return {
                "is_contract": True,
                "address": address,
                "has_bytecode": len(bytecode) > 2,
                "bytecode_length": len(bytecode),
                "transaction_count": tx_count
            }
        except Exception as e:
            logger.error(f"Error getting contract info: {e}")
            return None


class EtherscanFreeAPI:
    """Etherscan API client using free tier (works without API key for some endpoints)."""
    
    def __init__(self, api_key: Optional[str] = None, network: str = "mainnet"):
        """
        Initialize Etherscan API client (free tier).
        
        Note: Free tier allows 5 calls/second, 100k calls/day.
        Some endpoints work without API key, others require free registration.
        """
        self.api_key = api_key  # Optional for free tier
        self.network = network
        
        base_urls = {
            "mainnet": "https://api.etherscan.io/api",
            "goerli": "https://api-goerli.etherscan.io/api",
            "sepolia": "https://api-sepolia.etherscan.io/api",
        }
        
        self.base_url = base_urls.get(network, base_urls["mainnet"])
    
    def _make_request(self, params: Dict[str, Any]) -> Dict:
        """Make API request (works without API key for some endpoints)."""
        if self.api_key:
            params["apikey"] = self.api_key
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "0":
                message = data.get("message", "").lower()
                if "rate limit" in message:
                    logger.warning("Etherscan rate limit reached. Consider using free tier API key.")
                elif "invalid api key" not in message:
                    logger.warning(f"Etherscan API: {data.get('message')}")
            
            return data
        except Exception as e:
            logger.error(f"Etherscan API request failed: {e}")
            return {"status": "0", "message": str(e)}
    
    def get_contract_source_code(self, address: str) -> Optional[Dict]:
        """Get verified contract source code (works with free tier)."""
        params = {
            "module": "contract",
            "action": "getsourcecode",
            "address": address
        }
        
        response = self._make_request(params)
        
        if response.get("status") == "1" and response.get("result"):
            result = response["result"][0]
            if result.get("SourceCode"):
                return {
                    "source_code": result.get("SourceCode", ""),
                    "contract_name": result.get("ContractName", ""),
                    "compiler_version": result.get("CompilerVersion", ""),
                    "optimization_used": result.get("OptimizationUsed", ""),
                    "abi": result.get("ABI", ""),
                }
        
        return None
    
    def get_contract_abi(self, address: str) -> Optional[str]:
        """Get contract ABI."""
        params = {
            "module": "contract",
            "action": "getabi",
            "address": address
        }
        
        response = self._make_request(params)
        
        if response.get("status") == "1" and response.get("result"):
            return response["result"]
        
        return None
    
    def get_token_info(self, address: str) -> Optional[Dict]:
        """Get ERC-20 token information."""
        params = {
            "module": "token",
            "action": "tokeninfo",
            "contractaddress": address
        }
        
        response = self._make_request(params)
        
        if response.get("status") == "1" and response.get("result"):
            return response["result"]
        
        return None


class BlockscoutAPI:
    """Blockscout API (alternative free block explorer)."""
    
    def __init__(self, base_url: str = "https://eth.blockscout.com/api"):
        """Initialize Blockscout API."""
        self.base_url = base_url
    
    def get_contract_source_code(self, address: str) -> Optional[Dict]:
        """Get contract source code from Blockscout."""
        try:
            url = f"{self.base_url}?module=contract&action=getsourcecode&address={address}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "1" and data.get("result"):
                result = data["result"][0]
                if result.get("SourceCode"):
                    return {
                        "source_code": result.get("SourceCode", ""),
                        "contract_name": result.get("ContractName", ""),
                        "abi": result.get("ABI", ""),
                    }
        except Exception as e:
            logger.error(f"Blockscout API error: {e}")
        
        return None


class DeFiAPIClient:
    """Client for DeFi protocol APIs - using free alternatives with fallback chain."""
    
    def __init__(self):
        """Initialize DeFi API client with free alternatives."""
        # The Graph Protocol (primary for DeFi data)
        self.graph = GraphProtocolClient()
        
        # Etherscan free tier
        self.etherscan = EtherscanFreeAPI(api_key=os.getenv("ETHERSCAN_API_KEY"))
        
        # Blockscout as backup
        self.blockscout = BlockscoutAPI()
        
        # Web3 RPC for direct calls
        self.rpc_client = FreeRPCClient()
    
    def get_uniswap_pool_info(self, pool_address: str) -> Optional[Dict]:
        """
        Get Uniswap pool information using The Graph Protocol.
        
        Args:
            pool_address: Uniswap pool address
            
        Returns:
            Pool information
        """
        # Try Uniswap V3 first
        pool_data = self.graph.query_uniswap_v3_pool(pool_address)
        if pool_data:
            return {
                "address": pool_address,
                "type": "Uniswap V3 Pool",
                "data": pool_data
            }
        
        # Try Uniswap V2
        pool_data = self.graph.query_uniswap_v2_pool(pool_address)
        if pool_data:
            return {
                "address": pool_address,
                "type": "Uniswap V2 Pool",
                "data": pool_data
            }
        
        # Fallback to contract source code
        source = self.get_contract_source_code(pool_address)
        if source:
            return {
                "address": pool_address,
                "type": "Uniswap Pool (source code only)",
                "source_code": source.get("source_code")
            }
        
        return None
    
    def get_aave_market_info(self, market_address: str) -> Optional[Dict]:
        """
        Get Aave market information using The Graph Protocol.
        
        Args:
            market_address: Aave market address
            
        Returns:
            Market information
        """
        # Use The Graph for Aave data
        market_data = self.graph.query_aave_market(market_address)
        if market_data:
            return {
                "address": market_address,
                "type": "Aave Market",
                "data": market_data
            }
        
        # Fallback to contract source code
        source = self.get_contract_source_code(market_address)
        if source:
            return {
                "address": market_address,
                "type": "Aave Market (source code only)",
                "source_code": source.get("source_code")
            }
        
        return None
    
    def get_contract_source_code(self, contract_address: str) -> Optional[Dict]:
        """
        Get contract source code using fallback chain.
        
        Args:
            contract_address: Contract address
            
        Returns:
            Contract source code information
        """
        # Try Etherscan first
        source = self.etherscan.get_contract_source_code(contract_address)
        if source and source.get("source_code"):
            return source
        
        # Try Blockscout as backup
        source = self.blockscout.get_contract_source_code(contract_address)
        if source and source.get("source_code"):
            return source
        
        return None
    
    def format_on_chain_data(self, contract_address: str) -> str:
        """
        Format on-chain data for LLM context using all available sources.
        
        Args:
            contract_address: Contract address to analyze
            
        Returns:
            Formatted string with on-chain data
        """
        info_parts = []
        
        # Get contract source code (from any free source)
        source = self.get_contract_source_code(contract_address)
        if source:
            info_parts.append(f"Contract Name: {source.get('contract_name', 'Unknown')}")
            info_parts.append(f"Compiler Version: {source.get('compiler_version', 'Unknown')}")
            if source.get("source_code"):
                info_parts.append(f"\nSource Code Available: Yes (Verified)")
        
        # Get basic contract info via RPC
        if self.rpc_client and self.rpc_client.w3:
            contract_info = self.rpc_client.get_contract_info(contract_address)
            if contract_info:
                if contract_info.get("is_contract"):
                    info_parts.append(f"\nContract Status: Verified Contract")
                    info_parts.append(f"Bytecode Length: {contract_info.get('bytecode_length', 'N/A')}")
                else:
                    info_parts.append(f"\nContract Status: EOA (Externally Owned Account)")
        
        # Get token info if applicable (Etherscan)
        token_info = self.etherscan.get_token_info(contract_address)
        if token_info:
            info_parts.append(f"\nToken Information:")
            info_parts.append(f"  Name: {token_info.get('tokenName', 'N/A')}")
            info_parts.append(f"  Symbol: {token_info.get('symbol', 'N/A')}")
            info_parts.append(f"  Decimals: {token_info.get('decimals', 'N/A')}")
            info_parts.append(f"  Total Supply: {token_info.get('totalSupply', 'N/A')}")
        
        if not info_parts:
            return f"Limited on-chain data available for address: {contract_address}\n(Using free tier APIs - source code only available for verified contracts)"
        
        return "\n".join(info_parts)
    
    def get_defi_protocol_data(self, protocol_type: str, address: str) -> Optional[Dict]:
        """
        Get DeFi protocol data using The Graph.
        
        Args:
            protocol_type: Type of protocol (uniswap_v2, uniswap_v3, aave_v2)
            address: Protocol contract address
            
        Returns:
            Protocol data dictionary
        """
        if protocol_type == "uniswap_v2":
            return self.graph.query_uniswap_v2_pool(address)
        elif protocol_type == "uniswap_v3":
            return self.graph.query_uniswap_v3_pool(address)
        elif protocol_type == "aave_v2":
            return self.graph.query_aave_market(address)
        else:
            logger.warning(f"Unknown protocol type: {protocol_type}")
            return None


def create_blockchain_client() -> DeFiAPIClient:
    """
    Factory function to create blockchain API client.
    
    Returns:
        DeFiAPIClient instance
    """
    return DeFiAPIClient()
