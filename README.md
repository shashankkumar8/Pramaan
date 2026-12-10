# Pramaan — Evidence Research Workbench

Pramaan is an evidence-first Indian-equity research prototype. It turns a market-moving event into an inspectable research case: source screening, event-specific corroboration, claim-to-passage checks, deterministic quantitative analysis, and an educational paper-risk view.

## Release status

The full source release is prepared locally as `Pramaan_Final_Release.zip` and includes the React frontend, FastAPI backend, regression tests, CI workflow, deployment configuration, technical architecture, judge submission and demo script.

**This GitHub repository currently contains only this bootstrap README.** The complete source has not been pushed yet. The connected GitHub publishing interface used for this setup cannot transfer the local binary source archive or perform a local Git push.

## Publish the complete source

1. Download the release ZIP from the project handoff in the ChatGPT conversation.
2. Extract it and open PowerShell in the extracted `pramaan/` directory.
3. Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\publish.ps1
```

The script clones this repository, copies in the complete source tree, preserves the remote Git history, commits the files and pushes to `main`. Git for Windows and GitHub authentication must be available on the computer.

## Product principles

- A typed publisher label cannot promote custom text to a trusted source tier.
- Repeated syndication from one publisher does not count as independent corroboration.
- Unrelated event stories are not combined into one category-wide quorum.
- Numeric citation checks are tied to the cited passage, not unrelated market values.
- Synthetic fallback data is labelled; it must not be treated as a live quote or observed history.
- Browser-session paper ledgers are separated and bounded, but this is not account authentication.

## Validation recorded for the release

- Python compilation: passed.
- Focused local regression suite: 12 passed.
- Injection regression corpus: 30/30 attack cases flagged, 0/20 benign cases wrongly flagged.
- Full market-feed integration tests and local frontend production build were not completed in the editing environment because package-registry network access was unavailable. A GitHub Actions workflow is included to run the full checks after the complete source is pushed.

## Deployment after publishing

The complete source includes a root Dockerfile and Render Blueprint. Once the source has been pushed, deploy from the repository using the Render configuration. The intended service is a single-origin Docker web service in Singapore with `/health` as its health check. Free-tier local storage is ephemeral.

## Important limitations

Pramaan is an educational competition prototype. It is not a broker, a registered SEBI Research Analyst or Investment Adviser, and it does not execute real-money trades. Market history uses an unofficial interface and may be stale, rate-limited or unavailable. Event matching and injection screening are conservative heuristics, not proofs of truth or complete security. Model-generated text can still be wrong.

**Demo principle:** a market claim should not become a market conclusion until its evidence, uncertainty and quantitative assumptions can be inspected.
