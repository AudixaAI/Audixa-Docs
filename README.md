# Audixa Docs

This repository contains the Mintlify site for Audixa. Edit navigation and theme settings in `docs.json` and the shared Studio styles in `style.css`.

| Tab | Landing page | Other current pages |
| --- | --- | --- |
| Guides | `index.mdx` | `studio/` contains website walkthroughs. |
| Developer | `developer/quickstart.mdx` | `developer/` contains integration examples, the five endpoints and troubleshooting. |

The site covers API v1, with Guides and Developer as top-level tabs. The earlier dashboard and API sources remain in this repository for reference. The entries in `.mintignore` keep those pages out of the site.

The player in `snippets/voice-sample.jsx` uses prerecorded public samples from `assets/`. Playing a sample never starts a generation. Developer examples use the base URL and key from Profile → API. Keep real keys out of docs and examples.

## API reference

Edit `openapi.json` for v1 parameters, response fields, examples and errors. Keep the five `developer/` MDX pages for their stable URLs and short usage notes. Check changes against the developer router and tests in the 3.0 backend. Use OpenAPI 3.1 empty media type objects for raw audio alongside JSON on the 200 response so Mintlify preserves the JSON example.

Try it sends requests through Mintlify to the configured API. Sending a speech or conversation request spends credits. Use a mock for local interaction tests.

## Local checks

Run these commands in this directory with the Mintlify CLI and Python 3 installed.

```sh
python3 -B -m unittest test_docs_contract
mint validate
mint broken-links
```

Use `mint dev --port 3333` for a local preview alongside Studio. Check both tabs, mobile navigation, light and dark modes, voice playback and language tabs. Use `mint export --output ../Audixa-Mintlify.zip` for a static copy outside the repository.
