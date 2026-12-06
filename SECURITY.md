Security Policy — QuantPlan

Supported Versions

Version Supported
0.1.x ✅
< 0.1 ❌

Reporting a Vulnerability

If you find a security vulnerability in QuantPlan, please report it privately.

Do not open a public GitHub issue.

Contact: gitdeeper@gmail.com

Please include:

· A clear description
· Steps to reproduce
· Affected version(s)
· Any suggested fix

We aim to respond within 7 days.

Scope

QuantPlan is an analytical research framework. It computes Mosca-type
margins, stability metrics, and Monte Carlo simulations on synthetic assets.

It does not:

· Make network connections
· Collect or store personal data
· Execute untrusted code
· Persist any external state

Known limitations

· The synthetic assets in make_default_assets are illustrative, not real certificates.
· The Monte Carlo draws use fixed seeds for reproducibility (seed=20261205).
· The package is not a security-auditing tool: it is a research framework
  for studying decision stability under uncertainty.
· Rankings reported by QuantPlan are properties of the tested formulation
  (M_cert, M_refined) on the tested grid; they are not universal
  empirical claims about real-world migration.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
