---
title: Bug bounty program
lede: Bitfari is a new protocol for digital advertising and ambient social media that makes cities smarter. Help us keep it safe.
---
## Program overview

For more information about Bitfari, please [read the whitepaper](https://bitfari.org/whitepaper/).

This bug bounty program is focused on Bitfari’s smart contracts. The focus is preventing:

- Loss of user funds
- Loss of governance funds
- Theft of unclaimed ad space
- Freezing of unclaimed ad space
- Temporary freezing of funds
- Inability to access a smart contract

## Rewards by level

We measure threat level using a simplified 5-level scale, where threats in smart contracts come first and threats in websites/apps come second. The severity of an exploit is correlated with the entangled nature of the unit where it was found: a highly connected smart contract or module where a bug is found is, according to our scale, a bigger threat and we’ll pay accordingly for it to be found and fixed.

| Area | Severity | Reward |
|---|---|---|
| Smart contracts and blockchain | Critical | ~4K Faris |
| Smart contracts and blockchain | High | ~2K Faris |
| Smart contracts and blockchain | Medium | ~3K Faris |
| Smart contracts and blockchain | Low | ~1K Faris |
| Web and apps | Critical | ~2K Faris |

<p class="note">These payment figures are for mainnet. If a bug is found on testnet, we will pay half of the figures above.</p>

## Prioritized vulnerabilities

We are especially interested in receiving and rewarding vulnerabilities of the following types.

### Smart contracts and blockchain

- Logic errors, including user authentication errors
- Trusting trust/dependency vulnerabilities, including composability vulnerabilities
- Oracle failure/manipulation
- Novel governance attacks
- Economic/financial attacks
- Congestion and scalability, including running out of gas, block stuffing and susceptibility to frontrunning
- Consensus failures
- Cryptography problems: signature malleability, susceptibility to replay attacks, weak randomness, weak encryption
- Susceptibility to block timestamp manipulation
- Missing access controls / unprotected internal or debugging interfaces

### Websites and apps

- Remote code execution
- Trusting trust/dependency vulnerabilities
- Vertical privilege escalation
- XML external entities injection
- SQL injection
- LFI/RFI
- Horizontal privilege escalation
- Stored XSS
- Reflective XSS with impact
- CSRF with impact
- Direct object reference
- Internal SSRF
- Session fixation
- Insecure deserialization
- DOM XSS
- SSL misconfigurations
- SSL/TLS issues (weak crypto, improper setup)
- URL redirect
- Clickjacking
- Misleading Unicode text
