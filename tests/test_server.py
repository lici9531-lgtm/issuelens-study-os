"""Automated unit & integration tests for IssueLens Study OS backend."""

from __future__ import annotations

import base64
import http.cookiejar
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import cloud_store
import server
import v7_engine


class _FakeFirestoreBackend:
    """In-memory fake of Firestore REST v1 document storage for deterministic sharding tests."""

    def __init__(self) -> None:
        self.docs: dict[tuple[str, str], dict] = {}
        self.fail_writes = False
        self.patch_calls = 0

    def handle_request(self, url: str, *, method: str = "GET", payload=None, timeout: float = 8.0):
        base = url.split("?", 1)[0]
        marker = "/documents/"
        rel = base.split(marker, 1)[1]
        parts = [p for p in rel.split("/") if p]
        if method == "GET" and len(parts) == 1:
            col = parts[0]
            docs = [
                {"name": f"projects/test/databases/db/documents/{col}/{did}", "fields": fields}
                for (c, did), fields in self.docs.items()
                if c == col
            ]
            return {"documents": docs}
        col, did = parts[0], parts[1]
        if method == "GET":
            if (col, did) not in self.docs:
                raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
            return {"name": f"projects/test/databases/db/documents/{col}/{did}", "fields": self.docs[(col, did)]}
        if method == "PATCH":
            if self.fail_writes:
                raise urllib.error.HTTPError(url, 503, "Unavailable", {}, None)
            self.patch_calls += 1
            self.docs[(col, did)] = dict((payload or {}).get("fields") or {})
            return {"fields": self.docs[(col, did)]}
        if method == "DELETE":
            if self.fail_writes:
                raise urllib.error.HTTPError(url, 503, "Unavailable", {}, None)
            self.docs.pop((col, did), None)
            return {}
        raise AssertionError(f"Unexpected method {method}")


class FirestoreShardingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.fake = _FakeFirestoreBackend()
        cloud_store.invalidate_state_cache()
        cloud_store._SAVED_CUSTOM_JSON.clear()
        cloud_store._SAVED_OVERRIDE_JSON.clear()
        cloud_store._SAVED_SHARDS_INITIALIZED = False
        cloud_store._TEXT_CACHE.clear()
        cloud_store._ASSET_CACHE.clear()

    def test_v2_sharding_differential_writes_and_legacy_migration(self) -> None:
        # Seed legacy v1 monolithic payloadJson document
        legacy_state = {
            "nodeOverrides": {"kp-3.4.1": {"status": "mastered", "userNote": "MVCC ok"}},
            "customNodes": [{"id": "custom-1", "title": "Legacy Card"}],
            "importedDocs": [],
            "hot100": {"W01-1 两数之和": "blind_ac"},
            "resolvedBlindspots": [],
            "weakNodeIds": [],
            "mockHistory": [],
            "studyActivity": {"2026-12-27": 3},
            "srsReviews": {},
        }
        self.fake.docs[("issuelens_state", "primary")] = {
            "payloadJson": {"stringValue": json.dumps(legacy_state, ensure_ascii=False)},
        }

        with mock.patch.dict(
            os.environ,
            {"ISSUELENS_USE_FIRESTORE": "1", "ISSUELENS_FIRESTORE_PROJECT": "demo-proj", "ISSUELENS_FIRESTORE_DATABASE": "study-db"},
        ), mock.patch.object(cloud_store, "_firestore_request", side_effect=self.fake.handle_request):
            loaded = cloud_store.load_firestore_state(force_refresh=True)
            self.assertEqual(loaded["customNodes"][0]["id"], "custom-1")
            self.assertEqual(loaded["nodeOverrides"]["kp-3.4.1"]["status"], "mastered")

            # Save upgrades to v2 sharded collections
            loaded["customNodes"].append({"id": "custom-2", "title": "Second Card"})
            self.assertTrue(cloud_store.save_firestore_state(loaded))
            self.assertIn(("issuelens_state_custom_nodes", "custom-1"), self.fake.docs)
            self.assertIn(("issuelens_state_custom_nodes", "custom-2"), self.fake.docs)
            self.assertIn(("issuelens_state_node_overrides", "kp-3.4.1"), self.fake.docs)
            self.assertEqual(self.fake.docs[("issuelens_state", "primary")]["schemaVersion"]["integerValue"], "2")

            # Second save with only metadata change should only PATCH primary doc (differential write)
            patches_before = self.fake.patch_calls
            loaded["studyActivity"]["2026-12-28"] = 2
            cloud_store.save_firestore_state(loaded)
            self.assertEqual(self.fake.patch_calls - patches_before, 1)

            # Deleting custom-1 deletes its shard doc
            loaded["customNodes"] = [c for c in loaded["customNodes"] if c["id"] != "custom-1"]
            cloud_store.save_firestore_state(loaded)
            self.assertNotIn(("issuelens_state_custom_nodes", "custom-1"), self.fake.docs)

            # Reload v2 cleanly
            reloaded = cloud_store.load_firestore_state(force_refresh=True)
            self.assertEqual([c["id"] for c in reloaded["customNodes"]], ["custom-2"])
            self.assertEqual(reloaded["nodeOverrides"]["kp-3.4.1"]["userNote"], "MVCC ok")

    def test_fail_closed_on_firestore_error(self) -> None:
        self.fake.fail_writes = True
        with mock.patch.dict(
            os.environ,
            {"ISSUELENS_USE_FIRESTORE": "1", "ISSUELENS_FIRESTORE_PROJECT": "demo-proj"},
        ), mock.patch.object(cloud_store, "_firestore_request", side_effect=self.fake.handle_request):
            with self.assertRaises(cloud_store.FirestorePersistenceError):
                cloud_store.save_firestore_state({"customNodes": [], "nodeOverrides": {}})

    def test_imported_text_and_asset_roundtrip(self) -> None:
        with mock.patch.dict(
            os.environ,
            {"ISSUELENS_USE_FIRESTORE": "1", "ISSUELENS_FIRESTORE_PROJECT": "demo-proj"},
        ), mock.patch.object(cloud_store, "_firestore_request", side_effect=self.fake.handle_request):
            cloud_store.save_firestore_imported_text("imp-1", "note.md", "# Hello Cloud")
            cloud_store._TEXT_CACHE.clear()
            self.assertEqual(cloud_store.load_firestore_imported_text("imp-1"), "# Hello Cloud")

            raw = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
            cloud_store.save_firestore_asset("paste_1.png", raw, "image/png")
            cloud_store._ASSET_CACHE.clear()
            got = cloud_store.load_firestore_asset("paste_1.png")
            self.assertEqual(got, (raw, "image/png"))


class ServerIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmpdir = tempfile.TemporaryDirectory()
        tmp = Path(cls.tmpdir.name)
        cls.orig_state_file = server.STATE_FILE
        cls.orig_lock_file = server.STATE_LOCK_FILE
        cls.orig_imp_dir = server.IMPORTED_DOCS_DIR
        cls.orig_imp_assets = server.IMPORTED_ASSETS_DIR
        server.STATE_FILE = tmp / "user_state.json"
        server.STATE_LOCK_FILE = tmp / ".user_state.lock"
        server.IMPORTED_DOCS_DIR = tmp / "imported_docs"
        server.IMPORTED_ASSETS_DIR = tmp / "imported_assets"
        server.IMPORTED_DOCS_DIR.mkdir(parents=True, exist_ok=True)
        server.IMPORTED_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

        cls.env_patch = mock.patch.dict(
            os.environ,
            {
                "ISSUELENS_PASSWORD": "test-pass-strong-99",
                "ISSUELENS_TOKEN": "tok_0123456789abcdef0123456789ab",
                "ISSUELENS_USE_FIRESTORE": "0",
                "ISSUELENS_TZ": "Asia/Shanghai",
                "K_SERVICE": "issuelens-test",
            },
        )
        cls.env_patch.start()
        v7_engine._CACHED_SESSION_SECRET = None
        v7_engine._LOGIN_FAILURES.clear()
        v7_engine._GLOBAL_LOGIN_FAILURES.clear()
        v7_engine._REVOKED_TOKENS.clear()
        server.invalidate_bootstrap_cache()

        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.StudyHandbookHandler)
        cls.port = cls.httpd.server_address[1]
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.env_patch.stop()
        server.STATE_FILE = cls.orig_state_file
        server.STATE_LOCK_FILE = cls.orig_lock_file
        server.IMPORTED_DOCS_DIR = cls.orig_imp_dir
        server.IMPORTED_ASSETS_DIR = cls.orig_imp_assets
        cls.tmpdir.cleanup()

    def _req(self, path: str, *, method: str = "GET", data=None, headers=None, opener=None, raw_body: bytes | None = None):
        h = dict(headers or {})
        body = raw_body
        if data is not None:
            body = json.dumps(data).encode("utf-8")
            h.setdefault("Content-Type", "application/json")
        r = urllib.request.Request(self.base + path, data=body, headers=h, method=method)
        try:
            resp = opener.open(r, timeout=10) if opener else urllib.request.urlopen(r, timeout=10)
            return resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as exc:
            return exc.code, dict(exc.headers), exc.read()

    def test_security_headers_and_unauth_isolation(self) -> None:
        st, hdrs, _ = self._req("/")
        self.assertEqual(st, 200)
        low = {k.lower(): v for k, v in hdrs.items()}
        self.assertIn("content-security-policy", low)
        self.assertEqual(low.get("x-frame-options"), "DENY")
        self.assertEqual(low.get("x-content-type-options"), "nosniff")
        self.assertIn("referrer-policy", low)

        st_status, _, raw_status = self._req("/api/auth/status")
        self.assertEqual(st_status, 200)
        js = json.loads(raw_status.decode("utf-8"))
        self.assertTrue(js["authRequired"])
        self.assertFalse(js["authenticated"])
        self.assertIn("capabilities", js)

        st_boot, hdrs_boot, _ = self._req("/api/bootstrap")
        self.assertEqual(st_boot, 401)
        self.assertEqual({k.lower(): v for k, v in hdrs_boot.items()}.get("x-content-type-options"), "nosniff")

        st_fig, _, _ = self._req("/assets/pdf_figs/btree-backtable.webp")
        self.assertEqual(st_fig, 401)
        st_studio, _, _ = self._req("/assets/studio_figs/redis-arch-cache.webp")
        self.assertEqual(st_studio, 401)

    def test_bearer_separation_and_no_sourcedir_leak(self) -> None:
        # Password must NOT be accepted as Bearer when ISSUELENS_TOKEN is configured
        st_bad, _, _ = self._req("/api/bootstrap", headers={"Authorization": "Bearer test-pass-strong-99"})
        self.assertEqual(st_bad, 401)

        st_ok, _, raw = self._req("/api/bootstrap", headers={"Authorization": "Bearer tok_0123456789abcdef0123456789ab"})
        self.assertEqual(st_ok, 200)
        data = json.loads(raw.decode("utf-8"))
        self.assertNotIn("sourceDir", data)
        self.assertEqual(data.get("sourceMode"), "cloud")
        self.assertGreaterEqual(len(data["nodes"]), 158)
        self.assertGreaterEqual(len(data["notes"]), 24)

        st_studio_ok, hdrs_studio, body_studio = self._req(
            "/assets/studio_figs/redis-arch-cache.webp",
            headers={"Authorization": "Bearer tok_0123456789abcdef0123456789ab"},
        )
        self.assertEqual(st_studio_ok, 200)
        studio_hdrs_l = {k.lower(): v for k, v in hdrs_studio.items()}
        self.assertEqual(studio_hdrs_l.get("content-type"), "image/webp")
        self.assertEqual(studio_hdrs_l.get("cache-control"), "private, no-cache")
        self.assertTrue(bool(studio_hdrs_l.get("etag")))
        self.assertGreater(len(body_studio), 10000)

        import urllib.parse
        q_pid = urllib.parse.quote("W01-1 两数之和")
        st_g_unauth, _, _ = self._req(f"/api/hot100/guide?id={q_pid}")
        self.assertEqual(st_g_unauth, 401)
        st_g_ok, _, raw_g = self._req(
            f"/api/hot100/guide?id={q_pid}",
            headers={"Authorization": "Bearer tok_0123456789abcdef0123456789ab"},
        )
        self.assertEqual(st_g_ok, 200)
        g_js = json.loads(raw_g.decode("utf-8"))
        self.assertTrue(g_js["ok"])
        self.assertEqual(g_js["guide"]["lc"], "LC 1")
        self.assertGreaterEqual(len(g_js["guide"]["similarProblems"]), 2)

    def test_csrf_rejection_and_logout_revocation(self) -> None:
        # Non-JSON Content-Type rejected with 415
        st_ct, _, _ = self._req(
            "/api/auth/login",
            method="POST",
            raw_body=b'{"password":"test-pass-strong-99"}',
            headers={"Content-Type": "text/plain"},
        )
        self.assertEqual(st_ct, 415)

        # Cross-origin Origin rejected with 403
        st_orig, _, _ = self._req(
            "/api/auth/login",
            method="POST",
            data={"password": "test-pass-strong-99"},
            headers={"Origin": "https://evil.example.com"},
        )
        self.assertEqual(st_orig, 403)

        # Valid login -> cookie works -> logout revokes cookie server-side
        cj = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
        st_login, _, _ = self._req("/api/auth/login", method="POST", data={"password": "test-pass-strong-99"}, opener=opener)
        self.assertEqual(st_login, 200)
        cookie_val = next(c.value for c in cj if c.name == "issuelens_auth")

        st_authed, _, _ = self._req("/api/bootstrap", headers={"Cookie": f"issuelens_auth={cookie_val}"})
        self.assertEqual(st_authed, 200)

        st_out, _, _ = self._req("/api/auth/logout", method="POST", data={}, headers={"Cookie": f"issuelens_auth={cookie_val}"})
        self.assertEqual(st_out, 200)

        # Replaying stolen cookie after logout MUST fail with 401
        st_replayed, _, _ = self._req("/api/bootstrap", headers={"Cookie": f"issuelens_auth={cookie_val}"})
        self.assertEqual(st_replayed, 401)

    def test_xff_spoofing_cannot_bypass_cloud_run_rate_limit(self) -> None:
        v7_engine._LOGIN_FAILURES.clear()
        v7_engine._GLOBAL_LOGIN_FAILURES.clear()
        # Attacker rotates leftmost spoofed IP while GFE appends same real IP on the right
        for i in range(v7_engine.LOGIN_MAX_ATTEMPTS):
            st, _, _ = self._req(
                "/api/auth/login",
                method="POST",
                data={"password": "wrong-password"},
                headers={"X-Forwarded-For": f"10.0.0.{i + 1}, 203.0.113.55"},
            )
            self.assertEqual(st, 401)
        st_locked, _, _ = self._req(
            "/api/auth/login",
            method="POST",
            data={"password": "wrong-password"},
            headers={"X-Forwarded-For": "10.0.0.250, 203.0.113.55"},
        )
        self.assertEqual(st_locked, 429)
        v7_engine._LOGIN_FAILURES.clear()
        v7_engine._GLOBAL_LOGIN_FAILURES.clear()

    def test_cloud_pdf_import_guard_and_md_import(self) -> None:
        auth_h = {"Authorization": "Bearer tok_0123456789abcdef0123456789ab"}
        with mock.patch.object(server, "is_pdf_extract_available", return_value=False):
            st_pdf, _, raw_pdf = self._req(
                "/api/import",
                method="POST",
                data={"filename": "sample.pdf", "contentBase64": base64.b64encode(b"%PDF-1.4").decode("ascii")},
                headers=auth_h,
            )
            self.assertEqual(st_pdf, 400)
            self.assertIn("poppler-utils", raw_pdf.decode("utf-8"))

        md_b64 = base64.b64encode("# 云端测试笔记\n\n内容校验通过".encode("utf-8")).decode("ascii")
        st_md, _, raw_md = self._req(
            "/api/import",
            method="POST",
            data={"filename": "cloud-test.md", "contentBase64": md_b64},
            headers=auth_h,
        )
        self.assertEqual(st_md, 200)
        res = json.loads(raw_md.decode("utf-8"))
        self.assertTrue(res["ok"])

    def test_firestore_write_failure_returns_503(self) -> None:
        auth_h = {"Authorization": "Bearer tok_0123456789abcdef0123456789ab"}
        with mock.patch.object(server, "is_firestore_enabled", return_value=True), mock.patch.object(
            server, "save_firestore_state", side_effect=cloud_store.FirestorePersistenceError("simulated outage")
        ):
            st, _, raw = self._req(
                "/api/node/create",
                method="POST",
                data={"title": "Should Fail Closed"},
                headers=auth_h,
            )
            self.assertEqual(st, 503)
            self.assertIn("simulated outage", raw.decode("utf-8"))

    def test_srs_spacing_curve_and_partial_auto_promotion(self) -> None:
        auth_h = {"Authorization": "Bearer tok_0123456789abcdef0123456789ab"}
        target_id = "kp-1.1.2"

        # 1. Mark partial -> schedules 48h cooldown (streak=0)
        st, _, raw = self._req("/api/node/state", method="POST", data={"id": target_id, "status": "partial"}, headers=auth_h)
        self.assertEqual(st, 200)
        js = json.loads(raw.decode("utf-8"))
        self.assertEqual(js["srsReviews"][target_id]["intervalHours"], 48)
        self.assertEqual(js["srsReviews"][target_id]["streak"], 0)

        # 2. First SRS pass -> auto-promotes partial -> mastered and schedules 168h (7d)
        st1, _, raw1 = self._req("/api/srs/complete", method="POST", data={"id": target_id, "outcome": "pass"}, headers=auth_h)
        self.assertEqual(st1, 200)
        js1 = json.loads(raw1.decode("utf-8"))
        self.assertEqual(js1["nextIntervalHours"], 168)
        self.assertEqual(js1["promotedNodeId"], target_id)
        self.assertEqual(js1["srsReviews"][target_id]["intervalHours"], 168)
        self.assertEqual(js1["srsReviews"][target_id]["streak"], 1)

        # Verify persisted status is now mastered in bootstrap
        st_b, _, raw_b = self._req("/api/bootstrap", headers=auth_h)
        self.assertEqual(st_b, 200)
        boot = json.loads(raw_b.decode("utf-8"))
        node_after = next(n for n in boot["nodes"] if n["id"] == target_id)
        self.assertEqual(node_after["status"], "mastered")

        # 3. Second SRS pass -> 360h (15d); third pass -> 720h (30d)
        st2, _, raw2 = self._req("/api/srs/complete", method="POST", data={"id": target_id, "outcome": "pass"}, headers=auth_h)
        self.assertEqual(st2, 200)
        self.assertEqual(json.loads(raw2.decode("utf-8"))["nextIntervalHours"], 360)

        st3, _, raw3 = self._req("/api/srs/complete", method="POST", data={"id": target_id, "outcome": "pass"}, headers=auth_h)
        self.assertEqual(st3, 200)
        self.assertEqual(json.loads(raw3.decode("utf-8"))["nextIntervalHours"], 720)

        # 4. Forgotten ("again") -> resets to 24h rapid rescue
        st4, _, raw4 = self._req("/api/srs/complete", method="POST", data={"id": target_id, "outcome": "again"}, headers=auth_h)
        self.assertEqual(st4, 200)
        js4 = json.loads(raw4.decode("utf-8"))
        self.assertEqual(js4["nextIntervalHours"], 24)
        self.assertEqual(js4["srsReviews"][target_id]["intervalHours"], 24)
        self.assertEqual(js4["srsReviews"][target_id]["streak"], 0)


class CatalogTeachTestAlignmentTest(unittest.TestCase):
    """Enforce 100% bespoke textbook depth, zero shared templates, and strict teach-test alignment across all 158 nodes."""

    def test_all_158_nodes_unique_bespoke_and_aligned(self) -> None:
        import re
        from collections import defaultdict

        bootstrap = server.build_bootstrap_payload()
        nodes = [n for n in bootstrap["nodes"] if not n.get("isCustom")]
        self.assertGreaterEqual(len(nodes), 158)

        dup_groups: dict[str, list[str]] = defaultdict(list)
        missing_v11 = []
        missing_takeaways = []
        missing_feynman = []
        thin_sections = []
        unaligned_nodes = []

        for n in nodes:
            code = n["code"]
            rich = n.get("rich") or {}
            if not rich.get("v11Aligned"):
                missing_v11.append(code)
            takeaways = rich.get("coreTakeaways") or []
            if len(takeaways) < 3:
                missing_takeaways.append(code)
            if not n.get("isBespokeFeynman") or not rich.get("kidAnalogy") or not rich.get("tinyExample"):
                missing_feynman.append(code)

            secs = rich.get("deepSections") or []
            sec_chars = sum(len(str(s.get("body", ""))) + sum(len(str(b)) for b in (s.get("bullets") or [])) for s in secs)
            if len(secs) < 2 or sec_chars < 500:
                thin_sections.append((code, len(secs), sec_chars))
            sig = "||".join(str(s.get("title", "")) + "::" + str(s.get("body", ""))[:80] for s in secs)
            dup_groups[sig].append(code)

            tree = rich.get("interviewTree") or []
            self.assertGreaterEqual(len(tree), 3, f"{code} must have 3-tier interviewTree")

            teach_corpus = " ".join(
                [str(rich.get("intuition", "")), str(rich.get("kidAnalogy", "")), str(rich.get("tinyExample", ""))]
                + [str(t) for t in takeaways]
                + [
                    str(s.get("title", "")) + " " + str(s.get("body", "")) + " " + " ".join(s.get("bullets") or [])
                    for s in secs
                ]
            ).lower()

            # Verify every interviewTree keyPoint shares core ASCII technical terms or 2-char Chinese concepts with teach_corpus
            bad_kps = []
            for item in tree:
                for kp in (item.get("keyPoints") or []):
                    kp_low = str(kp).lower().strip()
                    ascii_terms = [w for w in re.findall(r"[a-z][a-z0-9_.-]{2,}", kp_low) if w not in ("the", "and", "for", "with")]
                    cjk_chars = "".join(re.findall(r"[\u4e00-\u9fff]+", kp_low))
                    cjk_bigrams = [cjk_chars[i : i + 2] for i in range(max(0, len(cjk_chars) - 1))]
                    matched = (
                        (kp_low in teach_corpus)
                        or any(w in teach_corpus for w in ascii_terms)
                        or any(bg in teach_corpus for bg in cjk_bigrams)
                    )
                    if not matched:
                        bad_kps.append(kp)
            if bad_kps:
                unaligned_nodes.append((code, bad_kps))

        dups = [codes for codes in dup_groups.values() if len(codes) > 1]
        self.assertEqual(missing_v11, [], f"Nodes missing v11/v12 master notes: {missing_v11}")
        self.assertEqual(dups, [], f"Duplicate boilerplate deepSections groups found: {dups}")
        self.assertEqual(missing_takeaways, [], f"Nodes missing >=3 coreTakeaways: {missing_takeaways}")
        self.assertEqual(missing_feynman, [], f"Nodes missing bespoke Feynman analogy/example: {missing_feynman}")
        self.assertEqual(thin_sections, [], f"Nodes with <3 deepSections: {thin_sections}")
        self.assertEqual(unaligned_nodes, [], f"Nodes with untaught interviewTree keyPoints: {unaligned_nodes[:10]}")

        # Guard against previously observed sibling-topic cross-contamination regressions
        by_code = {n["code"]: n for n in nodes}
        q_text = lambda c: " ".join(t["q"] + " " + " ".join(t.get("keyPoints", [])) for t in by_code[c]["rich"]["interviewTree"])
        self.assertNotIn("事务边界", q_text("1.1.1"))
        self.assertNotIn("alembic_version", q_text("2.2.3"))
        self.assertNotIn("tracemalloc", q_text("5.3.2"))
        self.assertNotIn("Next Greater", q_text("5.4.2"))
        self.assertNotIn("2MSL", q_text("8.3.4"))

    def test_every_catalog_node_has_visual_diagram(self) -> None:
        bootstrap = server.build_bootstrap_payload()
        nodes = [n for n in bootstrap["nodes"] if not n.get("isCustom")]
        self.assertGreaterEqual(len(nodes), 158)
        missing_imgs = []
        missing_files = []
        missing_version = []
        for n in nodes:
            imgs = (n.get("rich") or {}).get("realImages") or []
            if not imgs:
                missing_imgs.append(n["code"])
            for img in imgs:
                if img.get("type") == "static":
                    raw_path = str(img.get("path", ""))
                    if "?v=" not in raw_path:
                        missing_version.append((n["code"], raw_path))
                    fp = server.WEB_DIR / raw_path.split("?", 1)[0].lstrip("./")
                    if not fp.is_file():
                        missing_files.append((n["code"], str(fp)))
        self.assertEqual(missing_imgs, [], f"Nodes missing realImages: {missing_imgs}")
        self.assertEqual(missing_version, [], f"Static diagrams missing ?v= cache buster: {missing_version}")
        self.assertEqual(missing_files, [], f"Missing static diagram files: {missing_files}")

    def test_all_92_hot100_guides_valid_code_links_and_animations(self) -> None:
        import ast
        from hot100_guides import get_hot100_guide

        hot = server.parse_hot100_and_interviews()
        weeks = hot.get("weeks", [])
        all_probs = [p for w in weeks for p in w.get("problems", [])]
        self.assertEqual(len(all_probs), 92)

        for p in all_probs:
            pid = p["id"]
            g = get_hot100_guide(pid, weeks)
            self.assertIsNotNone(g, f"Missing Hot 100 guide for {pid}")
            code = g.get("code", "")
            self.assertTrue(code.strip(), f"Empty Python code for {pid}")
            ast.parse(code)
            n_lines = len(code.splitlines())

            steps = (g.get("anim") or {}).get("steps") or []
            self.assertGreaterEqual(len(steps), 4, f"{pid} needs >=4 animation steps")
            for st in steps:
                ln = st.get("line")
                self.assertTrue(1 <= ln <= n_lines, f"{pid} step line {ln} out of 1..{n_lines}")

            links = g.get("leetcodeLinks") or []
            self.assertGreaterEqual(len(links), 1, f"{pid} missing leetcodeLinks")
            for lk in links:
                self.assertTrue(str(lk.get("url", "")).startswith("https://leetcode.cn/"), f"Bad URL in {pid}: {lk}")

            sims = g.get("similarProblems") or []
            self.assertGreaterEqual(len(sims), 2, f"{pid} missing similarProblems")
            for sm in sims:
                self.assertTrue(str(sm.get("url", "")).startswith("https://leetcode.cn/"), f"Bad similar URL in {pid}: {sm}")

            diag = g.get("diagram") or {}
            self.assertTrue(diag.get("path"), f"{pid} missing diagram")
            if diag.get("type") == "static":
                raw_path = str(diag["path"])
                self.assertIn("?v=", raw_path, f"Hot 100 static diagram missing ?v= for {pid}: {raw_path}")
                fp = server.WEB_DIR / raw_path.split("?", 1)[0].lstrip("./")
                self.assertTrue(fp.is_file(), f"Missing static diagram for {pid}: {fp}")

    def test_glossary_covers_critical_jargon_and_scopes(self) -> None:
        import re

        src = (server.WEB_DIR / "js" / "glossary.js").read_text(encoding="utf-8")
        keys = {
            k.lower()
            for block in re.findall(r"keys:\s*\[([^\]]+)\]", src)
            for k in re.findall(r'"([^"]+)"', block)
        }
        self.assertGreaterEqual(len(keys), 150, f"Expected >=150 glossary keys, got {len(keys)}")
        must_have = [
            "wal", "mvcc", "2pc", "xid", "lsn", "buffer pool", "fsync", "checkpoint",
            "redo log", "undo log", "binlog", "acid", "innodb", "rr", "rc",
            "next-key lock", "gap lock", "gin", "jsonb", "fts", "pg_trgm", "bm25",
            "rrf", "hnsw", "pgvector", "mrr", "fpr", "ragas", "temporal split",
            "ttl", "lru", "lfu", "cow", "rdb", "aof", "zset", "gil", "asyncio",
            "sse", "websocket", "tls", "ca", "time_wait", "close_wait", "http/2",
            "dp", "dfs", "bfs", "bst", "lca", "trie", "dag", "cas", "oom", "qps",
        ]
        missing = [t for t in must_have if t not in keys]
        self.assertEqual(missing, [], f"Glossary missing critical terms: {missing}")
        for scope in (".feynman-kid-body", ".takeaways-list li", ".kp-step-card", ".compare-table td", ".boss-tier-card", ".ht-intuition"):
            self.assertIn(scope, src)
        self.assertIn("mouseover", src)

    def test_p0_hardening_guards(self) -> None:
        # 1. Dockerfile must copy all Hot 100 guide modules
        dockerfile = (server.ROOT_DIR / "Dockerfile").read_text(encoding="utf-8")
        for mod in ("hot100_guides.py", "hot100_guides_p1.py", "hot100_guides_p2.py"):
            self.assertIn(mod, dockerfile, f"Dockerfile missing {mod}")

        # 2. Hot 100 tutor must use single-pass highlightCode (no broken highlightPyLine)
        tutor_js = (server.WEB_DIR / "js" / "hot100_tutor.js").read_text(encoding="utf-8")
        self.assertIn('from "./highlighter.js"', tutor_js)
        self.assertNotIn("highlightPyLine", tutor_js)

        # 3. Offline math renderer must exist and be registered in SW + note_view + app
        math_js = server.WEB_DIR / "js" / "math_render.js"
        self.assertTrue(math_js.is_file(), "Missing web/js/math_render.js")
        self.assertIn("/js/math_render.js", (server.WEB_DIR / "sw.js").read_text(encoding="utf-8"))
        self.assertIn('from "./math_render.js"', (server.WEB_DIR / "js" / "note_view.js").read_text(encoding="utf-8"))
        self.assertIn('from "./math_render.js"', (server.WEB_DIR / "js" / "app.js").read_text(encoding="utf-8"))

        # 4. Bookshelf CTA must wire onOpenLab("live-flow")
        shelf_js = (server.WEB_DIR / "js" / "bookshelf_3d.js").read_text(encoding="utf-8")
        self.assertIn('onOpenLab?.("live-flow")', shelf_js)

        # 5. Firestore load_firestore_state must fail closed (raise FirestorePersistenceError) on HTTP 503
        cloud_store.invalidate_state_cache()
        with mock.patch.dict(os.environ, {"ISSUELENS_USE_FIRESTORE": "1", "GOOGLE_CLOUD_PROJECT": "demo-proj"}):
            with mock.patch.object(
                cloud_store,
                "_firestore_request",
                side_effect=urllib.error.HTTPError("https://firestore.googleapis.com", 503, "Unavailable", {}, None),
            ):
                with self.assertRaises(cloud_store.FirestorePersistenceError):
                    cloud_store.load_firestore_state(force_refresh=True)

            # While HTTP 404 (brand-new DB) still cleanly returns None
            with mock.patch.object(
                cloud_store,
                "_firestore_request",
                side_effect=urllib.error.HTTPError("https://firestore.googleapis.com", 404, "Not Found", {}, None),
            ):
                self.assertIsNone(cloud_store.load_firestore_state(force_refresh=True))

    def test_deep_content_audit_regressions(self) -> None:
        import re

        payload = server.build_bootstrap_payload()
        by_code = {n["code"]: n for n in payload["nodes"]}
        self.assertGreaterEqual(len(by_code), 158)

        # 1. Flagship 2.3.6 & 3.4.3 / 3.4.4 must keep PG 16 primary + MySQL InnoDB dual-track
        blob_236 = json.dumps(by_code["2.3.6"], ensure_ascii=False)
        for kw in (
            "Shared Buffers", "WAL Buffer", "pg_wal", "LSN", "Checkpoint",
            "FPW", "Doublewrite", "Autovacuum", "synchronous_commit", "wal_level",
            "Redo Log", "Undo Log", "Binlog", "2PC",
        ):
            self.assertIn(kw, blob_236, f"2.3.6 missing dual-track keyword: {kw}")

        blob_343 = json.dumps(by_code["3.4.3"], ensure_ascii=False)
        for kw in ("Write Skew", "SSI", "SIRead", "Next-Key Lock", "binlog_format"):
            self.assertIn(kw, blob_343, f"3.4.3 missing dual-track keyword: {kw}")

        blob_344 = json.dumps(by_code["3.4.4"], ensure_ascii=False)
        for kw in ("EXPLAIN (ANALYZE, BUFFERS)", "Heap Fetches", "VACUUM ANALYZE", "Keyset"):
            self.assertIn(kw, blob_344, f"3.4.4 missing dual-track keyword: {kw}")

        # 2. Zero stale degraded_rrf anywhere; zero stale Cloud Run in IssueLens Ch8 network nodes
        for code, node in by_code.items():
            blob = json.dumps(node, ensure_ascii=False)
            self.assertNotIn("degraded_rrf", blob, f"Stale degraded_rrf found in {code}")
            if code in {"8.3.2", "8.3.3", "8.3.4", "8.3.5"}:
                self.assertNotIn("Cloud Run", blob, f"Stale Cloud Run reference found in {code}")

        # 3. 5.2.3 Tool Calling loop must append assistant message before role='tool'
        self.assertIn("messages.append(msg)", by_code["5.2.3"]["rich"].get("codeExample", ""))

        # 4. 4.2.3 state machine must use unified 'verifying' + 'lease_expires_at' (no 'validating' drift)
        blob_423 = json.dumps(by_code["4.2.3"], ensure_ascii=False)
        self.assertNotIn("validating", blob_423)
        self.assertIn("verifying", blob_423)
        self.assertIn("lease_expires_at", blob_423)

        # 5. Expanded glossary must cover critical PG/AI/Ops audit terms with zero duplicate keys
        src = (server.WEB_DIR / "js" / "glossary.js").read_text(encoding="utf-8")
        raw_keys = [
            k.lower()
            for block in re.findall(r"keys:\s*\[([^\]]+)\]", src)
            for k in re.findall(r'"([^"]+)"', block)
        ]
        self.assertEqual(len(raw_keys), len(set(raw_keys)), "Duplicate keys found in glossary.js")
        key_set = set(raw_keys)
        for term in (
            "fpw", "doublewrite buffer", "visibility map", "write skew", "ssi",
            "shared buffers", "autovacuum", "synchronous_commit", "wal_level",
            "page lsn", "asyncpg", "nli", "sft", "cors", "docker-user",
            "flush_interval", "hybrid_rules",
        ):
            self.assertIn(term, key_set, f"glossary.js missing audited term: {term}")


if __name__ == "__main__":
    unittest.main()
