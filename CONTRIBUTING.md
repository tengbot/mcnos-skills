# Contributing to MCNOS Skills

Thanks for helping improve portable, governed marketing skills.

## Before opening a pull request

1. Keep each skill focused on one top-level business task.
2. Keep `SKILL.md` below 500 lines and move detailed contracts to one-level
   `references/` files.
3. Use English for source instructions, manifests, schemas, and fixture keys.
4. Declare permissions, approval gates, evidence expectations, cost class, and
   stop conditions explicitly.
5. Never include credentials, customer data, browser profiles, private policies,
   or executable hosted-runtime handlers.
6. Update schemas and test vectors together when changing a public contract.

Run the full validation suite:

```bash
python3 -m pip install -r requirements-dev.txt
python3 scripts/validate_repo.py
python3 scripts/validate_contracts.py
python3 -m unittest discover -s tests -v
```

Pull requests should explain the user-facing contract change, compatibility
impact, approval or permission implications, and the validation performed.
