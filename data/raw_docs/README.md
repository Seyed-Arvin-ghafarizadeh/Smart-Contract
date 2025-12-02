# Raw Documentation Directory

Place your documentation files here for processing.

## Supported Formats

- **PDF** (`.pdf`) - Solidity docs, audit reports
- **Markdown** (`.md`, `.markdown`) - ERC standards, guides
- **HTML** (`.html`, `.htm`) - Web documentation
- **Text** (`.txt`) - Plain text documents

## Recommended Documentation

1. **Solidity Documentation**
   - Official Solidity docs
   - Solidity style guide
   - Best practices guides

2. **ERC Standards**
   - ERC-20 (Token standard)
   - ERC-721 (NFT standard)
   - ERC-1155 (Multi-token standard)
   - Other relevant ERC standards

3. **Security Guides**
   - OpenZeppelin security practices
   - Smart contract security checklists
   - Common vulnerability patterns
   - Audit reports (public sources)

4. **DeFi Protocol Documentation**
   - Uniswap documentation
   - Aave protocol docs
   - Compound documentation
   - Curve Finance docs
   - Other DeFi protocols

5. **Gas Optimization Guides**
   - Gas optimization patterns
   - Storage optimization techniques
   - Best practices for gas efficiency

## Processing

After adding files, run:

```bash
python src/preprocess.py --input data/raw_docs --output data/clean
python src/build_vector_store.py --input data/clean/processed_chunks.json
```

