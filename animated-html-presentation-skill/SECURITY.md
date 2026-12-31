# Security
Report vulnerabilities through the repository's **Security → Report a vulnerability** (enable private
reporting in repository settings), not a public issue.

Design: deck text is inserted as text, never HTML; JSON is escaped; a Content-Security-Policy blocks
external scripts. The CSP allows inline scripts, which the single-file format needs, and https images,
which contact the image host when viewed. A built HTML file can be edited by anyone, so only open
decks from people you trust.
