import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parent


def read(relative_path):
    return (ROOT / relative_path).read_text(encoding="utf-8")


class DocsContractTests(unittest.TestCase):
    def test_mcp_prompt_and_agent_discovery(self):
        guide = read("studio/mcp.mdx")
        self.assertIn("\nAdd https://api.audixa.ai/mcp as the Audixa MCP server for text to speech\n", guide)
        instructions = json.loads(read("docs.json"))["markdown"]["instructions"]
        for source in (guide, instructions):
            self.assertIn("https://audixa.ai/agents.md", source)
            self.assertIn("https://api.audixa.ai/mcp", source)
            self.assertNotIn("preview", source.lower())
        self.assertIn("v1", instructions)

    def test_paid_only_sampler_truth_is_consistent(self):
        pages = [read(path) for path in ("guides/welcome.mdx", "quickstart.mdx", "guides/pricing.mdx")]
        for page in pages:
            self.assertIn("https://audixa.ai/voices", page)
            self.assertRegex(page, r"(?i)\$10 top-up|top-up of at least \*\*\$10")
            self.assertRegex(page, r"(?i)active\s+subscription|start a\s+subscription")

        combined = "\n".join(path.read_text(encoding="utf-8") for path in ROOT.rglob("*.mdx"))
        for stale_promise in (
            "10,000 free credits",
            "$0.10 (Trial)",
            "$0.10 in free balance",
            "topup balance never expires",
            "carries over indefinitely",
        ):
            self.assertNotIn(stale_promise.lower(), combined.lower())

    def test_quickstart_matches_the_v3_async_contract(self):
        source = read("quickstart.mdx")
        self.assertIn("POST /v3/tts", source)
        self.assertIn("GET /v3/tts?generation_id=...", source)
        self.assertRegex(source, r"at\s+least \*\*1 character\*\*")
        self.assertIn("minimum billable length of **30 characters (8 tokens)**", source)
        for field in ("text", "voice_id", "model", "audio_format"):
            self.assertGreaterEqual(source.count(field), 4, field)
        for status in ("IN_QUEUE", "GENERATING", "COMPLETED", "FAILED"):
            self.assertIn(status, read("api-reference/introduction.mdx") + source)
        for client in ("fetch(", "requests.post(", "curl --fail-with-body"):
            self.assertIn(client, source)

    def test_no_fictional_audixa_sdk_usage_remains(self):
        combined = "\n".join(path.read_text(encoding="utf-8") for path in ROOT.rglob("*.mdx"))
        for unsupported in (
            "pip install audixa",
            "npm install audixa",
            "import audixa\n",
            "from audixa import",
            "new Audixa(",
            "official SDK",
        ):
            self.assertNotIn(unsupported.lower(), combined.lower())

    def test_top_up_expiry_matches_backend_policy(self):
        combined = read("guides/pricing.mdx") + read("features/billing.mdx")
        self.assertRegex(combined, r"(?i)paused while a subscription is active|subscription is active, the expiry clock.*paused")
        self.assertGreaterEqual(len(re.findall(r"(?i)expire(?:s)? after (?:\*\*)?30", combined)), 2)

    def test_account_page_describes_soft_deactivation_and_separate_cancellation(self):
        source = read("features/account.mdx")
        self.assertRegex(source, r"(?i)soft account deactivation")
        self.assertRegex(source, r"(?i)does not cancel an\s+active subscription")
        self.assertIn("retained records", source)
        for unsupported_promise in (
            "Permanently remove all your personal data",
            "Delete all your **Generations** and **Clone Voices**",
            "Revoke all **API Keys**",
            "Cancel any active **Subscriptions**",
            "this data **cannot be recovered**",
        ):
            self.assertNotIn(unsupported_promise, source)

    def test_streaming_documents_only_supported_models(self):
        source = read("api-reference/streaming.mdx")
        self.assertNotIn("turbo", source.lower())
        self.assertIn("GET /v3/voices?model=base", source)
        self.assertIn("GET /v3/voices?model=advanced", source)
        self.assertIn("`cfg_weight` from `1.0` to `5.0`", source)
        self.assertIn("`speed` from `0.5` to `2.0`", source)

    def test_navigation_pages_and_internal_links_exist(self):
        config = json.loads(read("docs.json"))
        page_keys = {str(path.relative_to(ROOT).with_suffix("")) for path in ROOT.rglob("*.mdx")}

        published = {page for tab in config["navigation"]["tabs"] for group in tab["groups"] for page in group["pages"]}
        self.assertTrue(published <= page_keys, published - page_keys)
        link_pattern = re.compile(r'href="(/[^"]+)"|\]\((/[^)]+)\)')
        for page in [*(f"{key}.mdx" for key in published), "openapi.json"]:
            for match in link_pattern.finditer(read(page)):
                target = (match.group(1) or match.group(2)).split("#", 1)[0].strip("/") or "index"
                self.assertIn(target, published, f"{page} -> /{target}")

    def test_guides_and_developer_are_separate(self):
        navigation = json.loads(read("docs.json"))["navigation"]
        self.assertNotIn("versions", navigation)
        tabs = navigation["tabs"]
        self.assertEqual([tab["tab"] for tab in tabs], ["Guides", "Developer"])
        guides, developer = [
            [page for group in tab["groups"] for page in group["pages"]]
            for tab in tabs
        ]
        self.assertTrue(set(guides).isdisjoint(developer))
        self.assertEqual(guides[0], "index")
        self.assertEqual(developer[0], "developer/quickstart")
        self.assertCountEqual(guides, ["index"] + [f"studio/{p.stem}" for p in (ROOT / "studio").glob("*.mdx")])
        self.assertCountEqual(developer, [f"developer/{p.stem}" for p in (ROOT / "developer").glob("*.mdx")])
        for page in guides:
            source = read(f"{page}.mdx")
            self.assertNotRegex(source, r"(?mi)^api:|^```(?:python|javascript|bash|json)|x-api-key|AUDIXA_API_KEY|/v1/|Bearer |curl -")
            self.assertIn("https://audixa.ai/", source)

    def test_v1_api_reference_and_quickstart(self):
        tabs = json.loads(read("docs.json"))["navigation"]["tabs"]
        developer = next(tab for tab in tabs if tab["tab"] == "Developer")
        pages = [read(f"{page}.mdx") for group in developer["groups"] for page in group["pages"]]
        source = "\n".join(pages)
        spec = json.loads(read("openapi.json"))
        routes = [f"{method.upper()} {path}" for path, item in spec["paths"].items() for method in item]
        self.assertCountEqual(routes, [
            "GET /voices", "POST /speech", "POST /conversation", "GET /generations/{id}", "GET /credits",
        ])
        self.assertCountEqual(re.findall(r"^openapi: /openapi\.json (.+)$", source, re.M), routes)
        source += read("openapi.json")
        for old in ("/v4/", "/v3/", "x-api-key", "voice_id", "audio_format", "streaming"):
            self.assertNotIn(old, source.lower())
        for field in ("Authorization: Bearer", "audio_url", "download=true", "queued", "working", "done", "failed"):
            self.assertIn(field, read("developer/quickstart.mdx"))

    def test_production_base_url_matches_the_endpoint_reference(self):
        base = "https://api.audixa.ai/v1"
        for page in ("developer/quickstart.mdx", "developer/authentication.mdx"):
            self.assertIn(f"\n{base}\n", read(page))
            self.assertIn(f'export AUDIXA_BASE_URL="{base}"', read(page))
        config = json.loads(read("docs.json"))
        self.assertIn(base, config["markdown"]["instructions"])
        self.assertEqual(config["api"]["url"], "full")
        self.assertEqual(config["api"]["playground"]["display"], "interactive")
        spec = json.loads(read("openapi.json"))
        self.assertEqual(spec["servers"], [{"url": base}])
        self.assertEqual(spec["security"], [{"bearerAuth": []}])
        self.assertEqual(spec["components"]["securitySchemes"]["bearerAuth"]["scheme"], "bearer")

    def test_endpoint_fields_and_examples(self):
        spec = json.loads(read("openapi.json"))
        schemas = spec["components"]["schemas"]
        for name, fields in {
            "Speech": "voice text style speed language format",
            "Conversation": "turns language format",
            "Turn": "voice text style speed",
            "Voice": "id name kind gender language accent",
            "Generation": "id status format credits_used audio_url expires_at error",
            "GenerationError": "code message",
        }.items():
            self.assertCountEqual(schemas[name]["properties"], fields.split())
        for path, item in spec["paths"].items():
            for method, operation in item.items():
                with self.subTest(path=path):
                    responses = operation["responses"]
                    self.assertTrue({"401", "429"} <= responses.keys())
                    if method == "post":
                        self.assertTrue({"402", "409", "413", "422"} <= responses.keys())
                        self.assertIn("example", operation["requestBody"]["content"]["application/json"])
                    for response in responses.values():
                        if "$ref" in response:
                            response = spec["components"]["responses"][response["$ref"].split("/")[-1]]
                        content = response.get("content", {})
                        if "application/json" in content:
                            self.assertIn("example", content["application/json"])
        status = spec["paths"]["/generations/{id}"]["get"]["responses"]["200"]["content"]
        self.assertCountEqual(status, ["application/json", "audio/mpeg", "audio/wav"])
        done = status["application/json"]["example"]
        self.assertEqual(done["status"], "done")
        self.assertEqual(done["audio_url"], f'{spec["servers"][0]["url"]}/generations/{done["id"]}?download=true')

    def test_both_landing_pages_have_playable_examples(self):
        for page in ("index.mdx", "developer/quickstart.mdx"):
            self.assertIn("<VoiceSample", read(page))
        self.assertIn("speech?sample=reunion-excited", read("index.mdx"))
        for clip in ("hannah.mp3", "hannah-excited.mp3"):
            self.assertIn(clip, read("snippets/voice-sample.jsx"))
            self.assertGreater((ROOT / "assets" / clip).stat().st_size, 0)

    def test_mdx_frontmatter_and_fences_are_balanced(self):
        for path in ROOT.rglob("*.mdx"):
            source = path.read_text(encoding="utf-8")
            self.assertTrue(source.startswith("---\n"), path)
            self.assertGreaterEqual(source.count("\n---\n"), 1, path)
            self.assertEqual(source.count("```") % 2, 0, path)


if __name__ == "__main__":
    unittest.main()
