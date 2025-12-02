// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title SecureBank
 * @dev Secure banking contract with reentrancy protection using ReentrancyGuard modifier
 * @notice This contract demonstrates best practices for preventing reentrancy attacks
 */
contract SecureBank {
    // State variables
    mapping(address => uint) public balances;
    
    // Reentrancy guard state variable
    bool private locked;

    // Events for transparency and off-chain tracking
    event Deposit(address indexed user, uint amount, uint newBalance);
    event Withdrawal(address indexed user, uint amount, uint newBalance);

    /**
     * @dev Prevents a contract from calling itself, directly or indirectly.
     * Calling a `nonReentrant` function from another `nonReentrant`
     * function is not supported. It is possible to prevent this from happening
     * by making the `nonReentrant` function external, and make it call a
     * `private` function that does the actual work.
     */
    modifier nonReentrant() {
        require(!locked, "ReentrancyGuard: reentrant call");
        locked = true;
        _;
        locked = false;
    }

    /**
     * @dev Deposit ETH into the contract
     * @notice Sends ETH to the contract and increases your balance
     */
    function deposit() public payable {
        require(msg.value > 0, "Must deposit a positive amount");
        
        balances[msg.sender] += msg.value;
        
        emit Deposit(msg.sender, msg.value, balances[msg.sender]);
    }

    /**
     * @dev Withdraw ETH from the contract
     * @param _amount Amount of wei to withdraw
     * @notice Withdraws your deposited ETH. Protected against reentrancy attacks.
     */
    function withdraw(uint _amount) public nonReentrant {
        require(_amount > 0, "Must withdraw a positive amount");
        require(balances[msg.sender] >= _amount, "Insufficient balance");

        // CHECKS-EFFECTS-INTERACTIONS pattern:
        // 1. CHECKS: Validation done above (require statements)
        
        // 2. EFFECTS: Update state BEFORE external call
        balances[msg.sender] -= _amount;

        // 3. INTERACTIONS: External call happens LAST
        (bool sent, ) = msg.sender.call{value: _amount}("");
        require(sent, "Failed to send Ether");
        
        emit Withdrawal(msg.sender, _amount, balances[msg.sender]);
    }

    /**
     * @dev Get the user's current balance
     * @return User's balance in wei
     */
    function getUserBalance() public view returns (uint) {
        return balances[msg.sender];
    }

    /**
     * @dev Get specific user's balance (anyone can view)
     * @param _user Address to check balance for
     * @return Balance of the specified user in wei
     */
    function getBalanceOf(address _user) public view returns (uint) {
        return balances[_user];
    }

    /**
     * @dev Get the total contract balance
     * @return Total ETH stored in the contract in wei
     */
    function getContractBalance() public view returns (uint) {
        return address(this).balance;
    }

    /**
     * @dev Emergency withdraw all funds (for user's own balance only)
     * @notice Withdraws your entire balance in one transaction
     */
    function withdrawAll() public nonReentrant {
        uint amount = balances[msg.sender];
        require(amount > 0, "No balance to withdraw");

        balances[msg.sender] = 0;

        (bool sent, ) = msg.sender.call{value: amount}("");
        require(sent, "Failed to send Ether");
        
        emit Withdrawal(msg.sender, amount, 0);
    }
}

