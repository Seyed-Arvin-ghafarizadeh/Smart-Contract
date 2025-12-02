"""Prompt templates for RAG-based contract analysis."""

from typing import Optional, Dict


class PromptTemplates:
    """Prompt templates for different types of queries."""
    
    @staticmethod
    def contract_audit_prompt(context: str, contract_code: str, additional_info: Optional[str] = None) -> str:
        """
        Generate prompt for smart contract audit.
        
        Args:
            context: Retrieved context from knowledge base
            contract_code: Smart contract code to analyze
            additional_info: Optional additional information (e.g., on-chain data)
            
        Returns:
            Formatted prompt
        """
        prompt = f"""You are an expert AI Smart Contract and DeFi Auditor with deep knowledge of Solidity, Vyper, ERC standards, and DeFi protocols.

## Context from Knowledge Base:
{context}

## Smart Contract Code to Analyze:
```solidity
{contract_code}
```

{f"## Additional On-Chain Information:\n{additional_info}\n" if additional_info else ""}

## Your Tasks:

1. **Vulnerability Analysis**: Identify potential security vulnerabilities such as:
   - Reentrancy attacks
   - Integer overflow/underflow
   - Access control issues
   - Front-running vulnerabilities
   - Gas optimization issues
   - Logic errors
   - Any other security concerns

2. **Best Practices Check**: Evaluate adherence to:
   - ERC standards (if applicable)
   - OpenZeppelin best practices
   - Solidity style guide
   - Gas optimization patterns

3. **Risk Assessment**: Provide a risk rating (Low/Medium/High/Critical) for each identified issue.

4. **Recommendations**: Provide specific, actionable recommendations for:
   - Fixing vulnerabilities
   - Improving code quality
   - Optimizing gas usage
   - Enhancing security

5. **References**: Cite relevant documentation, ERC standards, or best practices from the context when applicable.

## Output Format:

Structure your response as follows:

### 🔍 Vulnerability Analysis
[List identified vulnerabilities with severity]

### ⚠️ Risk Assessment
[Overall risk assessment with ratings]

### 💡 Recommendations
[Specific improvement suggestions]

### 📚 References
[Relevant standards, docs, or best practices cited]

### 📝 Step-by-Step Explanation
[Detailed explanation of findings]

Answer clearly, concisely, and provide actionable insights. If the contract appears secure, state that clearly with reasoning."""
        
        return prompt
    
    @staticmethod
    def defi_protocol_prompt(context: str, protocol_query: str, on_chain_data: Optional[str] = None) -> str:
        """
        Generate prompt for DeFi protocol evaluation.
        
        Args:
            context: Retrieved context from knowledge base
            protocol_query: Query about DeFi protocol
            on_chain_data: Optional on-chain data about the protocol
            
        Returns:
            Formatted prompt
        """
        prompt = f"""You are an expert DeFi Protocol Analyst with deep knowledge of tokenomics, liquidity mechanisms, and DeFi security.

## Context from Knowledge Base:
{context}

## DeFi Protocol Query:
{protocol_query}

{f"## On-Chain Data:\n{on_chain_data}\n" if on_chain_data else ""}

## Your Tasks:

1. **Protocol Analysis**: Evaluate the protocol's:
   - Tokenomics and economic model
   - Liquidity mechanisms
   - Governance structure
   - Security architecture
   - Risk factors

2. **Comparison**: Compare with established protocols (Uniswap, Aave, Compound, etc.) when relevant.

3. **Risk Assessment**: Identify potential risks:
   - Smart contract risks
   - Economic risks
   - Governance risks
   - Market risks

4. **Recommendations**: Provide actionable advice for:
   - Protocol improvements
   - Risk mitigation
   - Best practices adoption

5. **References**: Cite relevant DeFi guides, protocols, or standards from the context.

## Output Format:

Structure your response as follows:

### 📊 Protocol Analysis
[Detailed analysis of the protocol]

### ⚖️ Comparison with Established Protocols
[Comparison with similar protocols]

### ⚠️ Risk Assessment
[Identified risks with severity ratings]

### 💡 Recommendations
[Actionable improvement suggestions]

### 📚 References
[Relevant documentation and standards]

Provide clear, actionable insights based on the context and best practices."""
        
        return prompt
    
    @staticmethod
    def general_query_prompt(context: str, question: str) -> str:
        """
        Generate prompt for general questions.
        
        Args:
            context: Retrieved context from knowledge base
            question: User's question
            
        Returns:
            Formatted prompt
        """
        prompt = f"""You are an expert AI assistant specializing in smart contracts, DeFi protocols, and blockchain development.

## Context from Knowledge Base:
{context}

## User Question:
{question}

## Your Task:

Provide a comprehensive, accurate answer based on the context provided. If the context doesn't fully answer the question, clearly state what information is available and what might be missing.

Structure your response clearly with:
- Direct answer to the question
- Relevant details from the context
- Examples or explanations when helpful
- References to standards or documentation when applicable

Answer in a clear, professional manner."""
        
        return prompt
    
    @staticmethod
    def code_optimization_prompt(context: str, contract_code: str, optimization_focus: Optional[str] = None) -> str:
        """
        Generate prompt for code optimization.
        
        Args:
            context: Retrieved context from knowledge base
            contract_code: Contract code to optimize
            optimization_focus: Optional focus area (gas, security, readability)
            
        Returns:
            Formatted prompt
        """
        focus_text = f"Focus on: {optimization_focus}" if optimization_focus else "Consider all optimization aspects"
        
        prompt = f"""You are an expert Solidity optimizer with deep knowledge of gas optimization, security best practices, and code quality.

## Context from Knowledge Base:
{context}

## Contract Code:
```solidity
{contract_code}
```

## Optimization Focus:
{focus_text}

## Your Tasks:

1. **Identify Optimization Opportunities**:
   - Gas optimization (storage, computation, external calls)
   - Code readability improvements
   - Security enhancements
   - Best practice adherence

2. **Provide Optimized Code**: Show before/after comparisons with explanations.

3. **Explain Trade-offs**: Discuss any trade-offs between optimizations (e.g., gas vs. readability).

4. **Reference Best Practices**: Cite relevant optimization guides from the context.

## Output Format:

### 🔧 Optimization Opportunities
[List identified areas for improvement]

### ✨ Optimized Code
[Show optimized code with explanations]

### ⚖️ Trade-offs
[Discuss any trade-offs]

### 📚 Best Practices Applied
[Reference relevant optimization guides]

Provide clear, actionable optimization suggestions."""
        
        return prompt


def get_prompt_template(query_type: str = "contract_audit") -> callable:
    """
    Get prompt template function by type.
    
    Args:
        query_type: Type of query (contract_audit, defi_protocol, general, code_optimization)
        
    Returns:
        Prompt template function
    """
    templates = {
        "contract_audit": PromptTemplates.contract_audit_prompt,
        "defi_protocol": PromptTemplates.defi_protocol_prompt,
        "general": PromptTemplates.general_query_prompt,
        "code_optimization": PromptTemplates.code_optimization_prompt,
    }
    
    return templates.get(query_type, PromptTemplates.contract_audit_prompt)

