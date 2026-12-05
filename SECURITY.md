# Security and privacy

Do not post credentials, real chat configuration, provider logs, drafts, or private screenshots in public issues. Runtime files belong outside the repository and are ignored as a second safeguard.

The optional Garden bridge uses local owner-level authentication. Never give it an untrusted endpoint or share the owner key. Its endpoint is restricted to loopback addresses.

If you find a vulnerability, use the repository's private vulnerability reporting option when available. Otherwise open a minimal issue asking for a private reporting channel without including secrets or exploit details. Do not assume that passing a secret scanner proves the absence of all sensitive information.

Main Dot is experimental. Review the code before running it against sensitive conversations.
