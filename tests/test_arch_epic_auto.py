import importlib.util
import contextlib
import io
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
MODEL_RESOLUTION_PATH = REPO_ROOT / "skills/_shared/model_resolution.py"
RUN_ARCH_EPIC_PATH = REPO_ROOT / "skills/arch-epic/scripts/run_arch_epic.py"


def load_module(path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class ArchEpicAutoModeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.model_resolution = load_module(
            MODEL_RESOLUTION_PATH,
            "arch_skill_model_resolution",
        )
        cls.run_arch_epic = load_module(
            RUN_ARCH_EPIC_PATH,
            "arch_skill_run_arch_epic",
        )

    def test_claude_family_version_shorthand_preserves_exact_version(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "Claude Opus 4.7 xhigh"
        )

        self.assertEqual(resolved.runtime, "claude")
        self.assertEqual(resolved.model, "claude-opus-4-7")
        self.assertEqual(resolved.effort, "xhigh")
        self.assertIn("exact model family/version", resolved.resolution_reason)

    def test_claude_fable_5_1_shorthand_resolves_to_full_model_id(self):
        cases = [
            ("Claude Fable 5.1 high", "high"),
            ("fable 5.1 xhigh", "xhigh"),
            ("claude-fable-5-1 max", "max"),
        ]

        for phrase, effort in cases:
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(phrase)
                self.assertEqual(resolved.runtime, "claude")
                self.assertEqual(resolved.model, "claude-fable-5-1")
                self.assertEqual(resolved.effort, effort)

    def test_codex_shorthand_resolves_against_available_model_names(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "codex gpt 5.4 mini high",
            codex_models=["gpt-6-sol", "gpt-5.4-mini"],
        )

        self.assertEqual(resolved.runtime, "codex")
        self.assertEqual(resolved.model, "gpt-5.4-mini")
        self.assertEqual(resolved.effort, "high")

    def test_codex_resolution_refuses_version_substitution(self):
        with self.assertRaises(self.model_resolution.ModelResolutionError):
            self.model_resolution.resolve_execution_phrase(
                "codex gpt-6-sol xhigh",
                codex_models=["gpt-5.3-codex", "gpt-5.4-mini"],
            )

    def test_codex_resolution_accepts_preferred_compact_alias(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "GPT6SOLXI",
            codex_models=["gpt-6-sol"],
        )

        self.assertEqual(resolved.runtime, "codex")
        self.assertEqual(resolved.model, "gpt-6-sol")
        self.assertEqual(resolved.effort, "xhigh")

    def test_codex_luna_shorthand_uses_version_six(self):
        for phrase in ("luna xhigh", "GPT6LUNAXI", "gpt-6-luna xhigh"):
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(
                    phrase,
                    codex_models=["gpt-6-luna"],
                )
                self.assertEqual(resolved.model, "gpt-6-luna")
                self.assertEqual(resolved.effort, "xhigh")

    def test_codex_defaults_to_newest_sol_xhigh_and_accepts_natural_names(self):
        for phrase, source in [("codex", "default"), ("sol", "explicit"),
                               ("gpt 6.1 sol", "explicit"), ("gpt-6.1-sol", "explicit"),
                               ("Sol 6.1", "explicit"), ("Sol6.1", "explicit"),
                               ("GPT61SOLXI", "explicit"),
                               ("GPT6.1SOLXI", "explicit")]:
            with self.subTest(phrase=phrase):
                result = self.model_resolution.resolve_execution_phrase(
                    phrase, codex_models=["gpt-6.1-sol", "gpt-6-astra", "gpt-6-sol"])
                expected = "gpt-6.2-sol" if phrase in ("codex", "sol") else "gpt-6.1-sol"
                self.assertEqual((result.runtime, result.model, result.effort),
                                 ("codex", expected, "xhigh"))
                self.assertEqual(result.model_source, source)
                expected_effort_source = "explicit" if phrase.endswith("XI") else "preference_default"
                self.assertEqual(result.effort_source, expected_effort_source)

    def test_sol_61_preserves_explicit_effort_and_requires_exact_availability(self):
        for effort in ("low", "medium", "high", "xhigh", "max"):
            with self.subTest(effort=effort):
                result = self.model_resolution.resolve_execution_phrase(
                    f"Sol 6.1 {effort}", codex_models=["gpt-6.1-sol"])
                self.assertEqual(result.effort, effort)
                self.assertEqual(result.effort_source, "explicit")
                self.assertEqual(
                    self.model_resolution.codex_model_or_profile_args(result.model, result.effort),
                    ["--model", "gpt-6.1-sol", "-c", f'model_reasoning_effort="{effort}"'])
        resolved = self.model_resolution.resolve_execution_phrase(
            "gpt-6.1-sol ultra", codex_models=["gpt-6.1-sol"])
        self.assertEqual(resolved.effort, "ultra")

    def test_astra_preserves_explicit_effort_and_requires_exact_availability(self):
        for effort in ("high", "max", "ultra"):
            result = self.model_resolution.resolve_execution_phrase(
                f"astra {effort}", codex_models=["gpt-6-astra"])
            self.assertEqual(result.effort, effort)
            self.assertEqual(result.effort_source, "explicit")
        result = self.model_resolution.resolve_execution_phrase(
            "codex", codex_models=["gpt-6-sol"])
        self.assertEqual(result.model, "gpt-6.2-sol")
        result = self.model_resolution.resolve_execution_phrase(
            "gpt-6.2-astra high", codex_models=["gpt-6-astra", "gpt-6.1-sol"])
        self.assertEqual(result.model, "gpt-6.2-astra")

    def test_astra_tracks_the_newest_release_without_losing_default_effort(self):
        cases = [
            ([], "gpt-6.3-astra"),
            (["gpt-6.2-astra"], "gpt-6.3-astra"),
            (["gpt-6.3-astra", "gpt-6.2-astra"], "gpt-6.3-astra"),
            (["gpt-6.10-astra", "gpt-6.3-astra", "gpt-7-sol"], "gpt-6.10-astra"),
        ]
        for catalog, expected in cases:
            with self.subTest(catalog=catalog):
                result = self.model_resolution.resolve_execution_phrase("astra", codex_models=catalog)
                self.assertEqual((result.model, result.effort), (expected, "xhigh"))
                self.assertEqual(result.effort_source, "preference_default")

    def test_astra_versions_and_efforts_survive_launch(self):
        catalog = ["gpt-6.2-astra", "gpt-6.3-astra", "gpt-6.4-astra"]
        for phrase, slug in [
            ("Astra 6.2", "gpt-6.2-astra"),
            ("6.2 Astra", "gpt-6.2-astra"),
            ("astra-6.3", "gpt-6.3-astra"),
            ("GPT-6.3 Astra", "gpt-6.3-astra"),
        ]:
            for effort in ("low", "medium", "high", "xhigh", "max", "ultra"):
                with self.subTest(phrase=phrase, effort=effort):
                    result = self.model_resolution.resolve_execution_phrase(
                        f"{phrase} {effort}", codex_models=catalog)
                    self.assertEqual(
                        self.model_resolution.codex_model_or_profile_args(result.model, result.effort),
                        ["--model", slug, "-c", f'model_reasoning_effort="{effort}"'])
        with self.assertRaises(self.model_resolution.ModelResolutionError):
            self.model_resolution.resolve_execution_phrase("Astra 6.9", codex_models=catalog)

    def test_astra_persistent_is_explicit_only_on_supported_models(self):
        catalog = ["gpt-6.3-astra", "gpt-6.2-astra"]
        result = self.model_resolution.resolve_execution_phrase("astra persistent", codex_models=catalog)
        self.assertEqual((result.model, result.effort), ("gpt-6.3-astra", "persistent"))
        with self.assertRaises(self.model_resolution.ModelResolutionError):
            self.model_resolution.resolve_execution_phrase("6.2 Astra persistent", codex_models=catalog)

    def test_bare_family_takes_its_newest_runnable_version(self):
        catalog = ["gpt-5.6-terra", "gpt-6.1-terra", "gpt-6.2-terra"]
        result = self.model_resolution.resolve_execution_phrase("terra xhigh", codex_models=catalog)
        self.assertEqual(result.model, "gpt-6.2-terra")
        result = self.model_resolution.resolve_execution_phrase("terra xhigh", codex_models=["gpt-5.6-terra"])
        self.assertEqual(result.model, "gpt-5.6-terra")
        result = self.model_resolution.resolve_execution_phrase("gpt-5.6-terra xhigh", codex_models=catalog)
        self.assertEqual(result.model, "gpt-5.6-terra")

    def test_sonnet_resolves(self):
        result = self.model_resolution.resolve_execution_phrase("sonnet medium", codex_models=[])
        self.assertEqual((result.runtime, result.model, result.effort), ("claude", "sonnet", "medium"))

    def test_explicit_older_models_are_preserved_without_astra_recommendation(self):
        cases = [("gpt-6-sol", "gpt-6-sol"), ("Sol 6", "gpt-6-sol"),
                 ("GPT6SOLXI", "gpt-6-sol"), ("astra", "gpt-6.3-astra"),
                 ("gpt 6 astra", "gpt-6-astra"), ("gpt-6-astra", "gpt-6-astra")]
        for phrase, model in cases:
            with self.subTest(phrase=phrase):
                result = self.model_resolution.resolve_execution_phrase(
                    phrase, codex_models=["gpt-6.1-sol", "gpt-6-sol", "gpt-6-astra"])
                self.assertEqual(result.model, model)
                self.assertEqual(result.effort, "xhigh")
                self.assertEqual(result.model_source, "explicit")
                self.assertNotIn("Recommend", result.resolution_reason)

    def test_codex_sol_preserves_explicit_xhigh_override(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "gpt-6-sol xhigh",
            codex_models=["gpt-6-sol"],
        )

        self.assertEqual(resolved.effort, "xhigh")
        self.assertEqual(resolved.effort_source, "explicit")

    def test_codex_terra_accepts_explicit_ultra(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "terra ultra",
            codex_models=["gpt-6.1-terra"],
        )

        self.assertEqual(resolved.model, "gpt-6.1-terra")
        self.assertEqual(resolved.effort, "ultra")
        self.assertEqual(resolved.effort_source, "explicit")

    def test_bare_terra_resolves_to_the_newest_terra(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "terra xhigh",
            codex_models=["gpt-5.6-terra", "gpt-6.1-terra"],
        )

        self.assertEqual(resolved.model, "gpt-6.1-terra")
        self.assertEqual(resolved.effort, "xhigh")

    def test_explicit_terra_version_is_preserved(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "GPT56TERRAXI",
            codex_models=["gpt-5.6-terra", "gpt-6.1-terra"],
        )

        self.assertEqual(resolved.model, "gpt-5.6-terra")

    def test_ultra_is_rejected_where_the_selected_runtime_does_not_support_it(self):
        cases = [
            (
                "Claude Opus 4.7 ultra",
                {},
            ),
            (
                "luna ultra",
                {"codex_models": ["gpt-6-luna"]},
            ),
            (
                "cursor agent composer 2.5 ultra",
                {"agent_models": ["composer-2.5-fast"]},
            ),
            (
                "kimi ultra",
                {"kimi_models": ["kimi-code/k3"]},
            ),
        ]

        for phrase, kwargs in cases:
            with self.subTest(phrase=phrase):
                with self.assertRaises(self.model_resolution.ModelResolutionError):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        **kwargs,
                    )

    def test_codex_resolution_rejects_blocked_base_models(self):
        for phrase in (
            "codex gpt 5.4 xhigh",
            "codex gpt-5.5 xhigh",
            "GBT55XI",
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "blocked Codex model",
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        codex_models=["gpt-6-sol", "gpt-5.4-mini"],
                    )

    def test_codex_argv_rejects_blocked_base_models(self):
        for model in ("gpt-5.4", "gpt-5.5"):
            with self.subTest(model=model):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "blocked Codex model",
                ):
                    self.model_resolution.codex_model_or_profile_args(
                        model,
                        "xhigh",
                    )

    def test_codex_accepts_fugu_profiles(self):
        cases = [
            ("Fugu", "fugu", "high"),
            ("Fugu high", "fugu", "high"),
            ("Codex Fugu Ultra", "fugu-ultra", "xhigh"),
            ("Codex Fugu Ultra xhigh", "fugu-ultra", "xhigh"),
            ("sakana fugu-ultra max", "fugu-ultra", "max"),
        ]

        for phrase, model, effort in cases:
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(
                    phrase,
                    codex_models=["gpt-6-sol"],
                )
                self.assertEqual(resolved.runtime, "codex")
                self.assertEqual(resolved.model, model)
                self.assertEqual(resolved.codex_profile, model)
                self.assertEqual(resolved.effort, effort)
                self.assertEqual(resolved.model_source, "codex_profile")

    def test_codex_fugu_refuses_unsupported_effort(self):
        for phrase in ("fugu xhigh", "Fugu Ultra ultra"):
            with self.subTest(phrase=phrase):
                with self.assertRaises(self.model_resolution.ModelResolutionError):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        codex_models=["fugu", "fugu-ultra"],
                    )

    def test_cursor_agent_model_resolves_with_encoded_effort(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "cursor agent composer-2.5-fast",
            agent_models=["composer-2.5-fast"],
        )

        self.assertEqual(resolved.runtime, "agent")
        self.assertEqual(resolved.model, "composer-2.5-fast")
        self.assertEqual(resolved.effort, "encoded-in-model")

    def test_cursor_agent_gpt_model_is_refused(self):
        with self.assertRaises(self.model_resolution.ModelResolutionError):
            self.model_resolution.resolve_execution_phrase(
                "agent gpt-5.4-xhigh",
                agent_models=["gpt-5.4-xhigh"],
            )

    def test_cursor_agent_resolution_refuses_model_substitution(self):
        with self.assertRaises(self.model_resolution.ModelResolutionError):
            self.model_resolution.resolve_execution_phrase(
                "cursor agent composer-2.5-fast",
                agent_models=["composer-2.5-slow"],
            )

    def test_kimi_k3_defaults_to_max_with_model_default_provenance(self):
        for phrase in ("kimi", "Kimi Code", "Kimi K3", "kimi-code/k3"):
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(
                    phrase,
                    kimi_models=["kimi-code/k3"],
                )

                self.assertEqual(resolved.runtime, "kimi")
                self.assertEqual(resolved.model, "kimi-code/k3")
                self.assertEqual(resolved.effort, "max")
                self.assertEqual(resolved.effort_source, "model_default")

    def test_kimi_k3_preserves_every_explicit_effort_override(self):
        for effort in ("low", "medium", "high", "xhigh", "max"):
            with self.subTest(effort=effort):
                resolved = self.model_resolution.resolve_execution_phrase(
                    f"kimi k3 {effort}",
                    kimi_models=["kimi-code/k3"],
                )

                self.assertEqual(resolved.effort, effort)
                self.assertEqual(resolved.effort_source, "explicit")

    def test_kimi_xhigh_alias_normalizes_without_counting_high_twice(self):
        for alias in ("extra-high", "extra high", "x-high", "x high"):
            with self.subTest(alias=alias):
                resolved = self.model_resolution.resolve_execution_phrase(
                    f"kimi k3 {alias}",
                    kimi_models=["kimi-code/k3"],
                )

                self.assertEqual(resolved.effort, "xhigh")
                self.assertEqual(resolved.effort_source, "explicit")

    def test_kimi_contradictory_efforts_fail_instead_of_defaulting(self):
        for phrase in (
            "kimi k3 low high",
            "kimi k3 medium xhigh",
            "kimi k3 extra-high low",
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "multiple distinct effort levels",
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        kimi_models=["kimi-code/k3"],
                    )

    def test_kimi_discovery_reads_top_level_model_alias_keys(self):
        payload = {
            "models": {
                "kimi-code/kimi-for-coding": {"name": "Kimi for coding"},
                "kimi-code/kimi-for-coding-highspeed": {},
                "kimi-code/k3": {"defaultEffort": "max"},
            }
        }
        completed = mock.Mock(returncode=0, stdout=json.dumps(payload))
        with mock.patch.object(
            self.model_resolution.shutil,
            "which",
            return_value="/usr/local/bin/kimi",
        ), mock.patch.object(
            self.model_resolution.subprocess,
            "run",
            return_value=completed,
        ) as run:
            models = self.model_resolution.discover_kimi_models()

        self.assertEqual(
            models,
            [
                "kimi-code/k3",
                "kimi-code/kimi-for-coding",
                "kimi-code/kimi-for-coding-highspeed",
            ],
        )
        self.assertEqual(
            run.call_args.args[0],
            ["kimi", "provider", "list", "--json"],
        )

    def test_kimi_discovery_fails_safe_for_unavailable_or_invalid_catalogs(self):
        completed_cases = [
            mock.Mock(returncode=1, stdout='{"models":{"kimi-code/k3":{}}}'),
            mock.Mock(returncode=0, stdout="not json"),
            mock.Mock(returncode=0, stdout='{"models":[]}'),
        ]
        with mock.patch.object(
            self.model_resolution.shutil,
            "which",
            return_value=None,
        ), mock.patch.object(self.model_resolution.subprocess, "run") as run:
            self.assertEqual(self.model_resolution.discover_kimi_models(), [])
            run.assert_not_called()

        for completed in completed_cases:
            with self.subTest(completed=completed), mock.patch.object(
                self.model_resolution.shutil,
                "which",
                return_value="/usr/local/bin/kimi",
            ), mock.patch.object(
                self.model_resolution.subprocess,
                "run",
                return_value=completed,
            ):
                self.assertEqual(self.model_resolution.discover_kimi_models(), [])

    def test_kimi_resolution_refuses_catalog_without_k3(self):
        with self.assertRaisesRegex(
            self.model_resolution.ModelResolutionError,
            "available Kimi model id",
        ):
            self.model_resolution.resolve_execution_phrase(
                "kimi k3",
                kimi_models=["kimi-code/kimi-for-coding"],
            )

    def test_kimi_resolution_refuses_explicit_non_k3_identity(self):
        for phrase in (
            "kimi-code/kimi-for-coding high",
            "Kimi K2.7 high",
            "K2.7 high",
            "Kimi K4 high",
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "name K3",
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        kimi_models=[
                            "kimi-code/k3",
                            "kimi-code/kimi-for-coding",
                        ],
                    )

    def test_kimi_mixed_provider_phrases_fail_loud(self):
        for phrase in (
            "kimi k3 and grok-4.5 high",
            "kimi k3 codex high",
            "moonshot k3 claude opus 4.7 high",
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "multiple runtime families",
                ):
                    self.model_resolution.resolve_execution_phrase(phrase)

    AGY_MODELS_OUTPUT = (
        "Fetching available models...\n"
        "gemini-4-neon-high\tGemini Neon (High)\n"
        "gemini-4-neon-xhigh\tGemini Neon (XHigh)\n"
        "gemini-4-neon-medium\tGemini Neon (Medium)\n"
        "gemini-4-neon-low\tGemini Neon (Low)\n"
        "gemini-4-carbon-medium\tGemini Carbon (Medium)\n"
        "gemini-4-carbon-high\tGemini Carbon (High)\n"
        "gemini-4-carbon-low\tGemini Carbon (Low)\n"
        "gemini-helium-high\tGemini Helium (High)\n"
        "gemini-helium-xhigh\tGemini Helium (XHigh)\n"
        "gemini-4-hydrogen-high\tGemini Hydrogen (High)\n"
        "claude-opus-5-5-high\tClaude Opus 5.5 (High)\n"
        "gpt-oss-120b-medium\tGPT-OSS 120B (Medium)\n"
    )
    AGY_CATALOG = [
        "gemini-4-carbon",
        "gemini-4-hydrogen",
        "gemini-4-neon",
        "gemini-helium",
    ]

    def test_agy_models_default_to_high_with_preference_provenance(self):
        for phrase, expected_model in (
            ("gemini", "gemini-4-neon"),
            ("agy", "gemini-4-neon"),
            ("Antigravity", "gemini-4-neon"),
            ("neon", "gemini-4-neon"),
            ("Gemini Neon", "gemini-4-neon"),
            ("Gemini 4 Neon", "gemini-4-neon"),
            ("helium", "gemini-helium"),
            ("Gemini Helium", "gemini-helium"),
            ("gemini-helium", "gemini-helium"),
            ("hydrogen", "gemini-4-hydrogen"),
            ("carbon", "gemini-4-carbon"),
        ):
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(
                    phrase,
                    agy_models=self.AGY_CATALOG,
                )
                self.assertEqual(resolved.runtime, "agy")
                self.assertEqual(resolved.model, expected_model)
                self.assertEqual(resolved.effort, "high")
                self.assertEqual(resolved.effort_source, "preference_default")

    def test_agy_preserves_explicit_model_and_effort(self):
        cases = [
            ("neon low", "gemini-4-neon", "low"),
            ("Gemini 4 Neon medium", "gemini-4-neon", "medium"),
            ("gemini-4-neon-xhigh", "gemini-4-neon", "xhigh"),
            ("gemini-4-neon high", "gemini-4-neon", "high"),
            ("antigravity agent neon high", "gemini-4-neon", "high"),
            ("helium xhigh", "gemini-helium", "xhigh"),
            ("gemini-helium-xhigh", "gemini-helium", "xhigh"),
            ("gemini-helium xhigh", "gemini-helium", "xhigh"),
            ("Gemini Hydrogen high", "gemini-4-hydrogen", "high"),
            ("Gemini 4 Carbon medium", "gemini-4-carbon", "medium"),
        ]
        for phrase, model, effort in cases:
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(
                    phrase,
                    agy_models=self.AGY_CATALOG,
                )
                self.assertEqual(resolved.runtime, "agy")
                self.assertEqual(resolved.model, model)
                self.assertEqual(resolved.effort, effort)
                self.assertEqual(resolved.effort_source, "explicit")

    def test_agy_rejects_efforts_a_model_does_not_offer(self):
        for phrase, allowed in (
            ("carbon xhigh", "supports only: high, low, medium$"),
            ("gemini-4-carbon-xhigh", "supports only: high, low, medium$"),
            ("neon max", "supports only: high, low, medium, xhigh$"),
            ("helium max", "supports only: high, low, medium, xhigh$"),
            ("gemini ultra", "supports only: high, low, medium, xhigh$"),
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError, allowed
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        agy_models=self.AGY_CATALOG,
                    )

    def test_agy_refuses_unlisted_or_rewritten_gemini_identity(self):
        for phrase, message in (
            ("gemini 4.5 neon high", "unsupported version '4.5'"),
            ("gemini 4.5 helium high", "unsupported version '4.5'"),
            ("gemini 3 flash high", "is not an agy model"),
            ("gemini 3 pro high", "is not an agy model"),
            ("gemini pro high", "is not an agy model"),
            ("gemini flash lite low", "is not an agy model"),
            ("gemini nano", "is not an agy model"),
            ("gemini 3 high", "without a model name"),
            ("gemini-9-nope high", "did not match an available agy model id"),
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    message,
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        agy_models=self.AGY_CATALOG,
                    )

    def test_agy_refuses_retired_argon_instead_of_running_carbon(self):
        for phrase in ("argon", "Gemini 4 Argon medium", "gemini-4-argon-high"):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError, "Argon is retired"
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase, agy_models=self.AGY_CATALOG
                    )

    def test_agy_catalog_without_carbon_names_the_ultra_requirement(self):
        with self.assertRaisesRegex(
            self.model_resolution.ModelResolutionError,
            "Google AI Ultra",
        ):
            self.model_resolution.resolve_execution_phrase(
                "carbon high",
                agy_models=["gemini-4-neon"],
            )

    def test_agy_mixed_provider_phrases_fail_loud(self):
        for phrase in (
            "agy opus high",
            "neon claude-opus-5-5 high",
            "agy gpt-oss-120b medium",
            "cursor agent neon",
            "gemini and kimi k3 high",
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "multiple runtime families",
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        agy_models=self.AGY_CATALOG,
                    )

    def test_agy_contradictory_efforts_fail_instead_of_defaulting(self):
        with self.assertRaisesRegex(
            self.model_resolution.ModelResolutionError,
            "multiple distinct effort levels",
        ):
            self.model_resolution.resolve_execution_phrase(
                "neon low high",
                agy_models=self.AGY_CATALOG,
            )

    def test_bare_agent_still_selects_cursor_without_an_agy_word(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "agent composer 2.5",
            agent_models=["composer-2.5-fast"],
        )
        self.assertEqual(resolved.runtime, "agent")

    def test_agy_model_parsing_strips_effort_suffixes(self):
        self.assertEqual(
            self.model_resolution.parse_agy_models(self.AGY_MODELS_OUTPUT),
            [
                "claude-opus-5-5",
                "gemini-4-carbon",
                "gemini-4-hydrogen",
                "gemini-4-neon",
                "gemini-helium",
                "gpt-oss-120b",
            ],
        )
        self.assertEqual(self.model_resolution.parse_agy_models("not a catalog\n"), [])

    def test_agy_discovery_runs_models_and_fails_safe(self):
        with mock.patch.object(
            self.model_resolution.shutil,
            "which",
            return_value="/usr/local/bin/agy",
        ), mock.patch.object(
            self.model_resolution.subprocess,
            "run",
            return_value=mock.Mock(returncode=0, stdout=self.AGY_MODELS_OUTPUT),
        ) as run:
            models = self.model_resolution.discover_agy_models()
        self.assertIn("gemini-4-neon", models)
        self.assertEqual(run.call_args.args[0], ["agy", "models"])

        with mock.patch.object(
            self.model_resolution.shutil,
            "which",
            return_value="/usr/local/bin/agy",
        ), mock.patch.object(
            self.model_resolution.subprocess,
            "run",
            return_value=mock.Mock(returncode=1, stdout=self.AGY_MODELS_OUTPUT),
        ):
            self.assertEqual(self.model_resolution.discover_agy_models(), [])

        with mock.patch.object(self.model_resolution.shutil, "which", return_value=None):
            self.assertEqual(self.model_resolution.discover_agy_models(), [])

    def test_agy_version_after_the_model_name_is_checked_not_dropped(self):
        for phrase in ("neon 4.5 high", "neon 5 high", "gemini neon 4.5 medium",
                       "neon v5", "helium 4"):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "unsupported version",
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase, agy_models=self.AGY_CATALOG
                    )
        for phrase, model in (("neon 4 high", "gemini-4-neon"),
                              ("gemini hydrogen 4 low", "gemini-4-hydrogen")):
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(
                    phrase, agy_models=self.AGY_CATALOG
                )
                self.assertEqual(resolved.model, model)

    def test_agy_rejects_other_model_names_and_unoffered_effort_words(self):
        for phrase, message in (
            ("gemini 4 neon pro", "'pro' is not an agy model"),
            ("agy composer", "'composer' is not an agy model"),
            ("neon composer 2.5", "'composer' is not an agy model"),
            ("neon minimal", "names effort 'minimal'"),
            ("gemini-4-neon-none", "names effort 'none'"),
            ("neon off", "names effort 'off'"),
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError, message
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase, agy_models=self.AGY_CATALOG
                    )

    def test_signed_out_agy_stops_before_any_launch(self):
        signed_out = mock.Mock(
            returncode=1, stdout="Please sign in to view available models\n"
        )
        with mock.patch.object(
            self.model_resolution.shutil, "which", return_value="/usr/local/bin/agy"
        ), mock.patch.object(
            self.model_resolution.subprocess, "run", return_value=signed_out
        ):
            with self.assertRaisesRegex(
                self.model_resolution.ModelResolutionError, "not signed in"
            ):
                self.model_resolution.discover_agy_models()
            with self.assertRaisesRegex(
                self.model_resolution.ModelResolutionError, "not signed in"
            ):
                self.model_resolution.resolve_execution_phrase("neon high")
            with self.assertRaisesRegex(
                self.model_resolution.ModelResolutionError, "not signed in"
            ):
                self.model_resolution.check_agy_ready("gemini-4-neon")

    def test_agy_readiness_requires_the_model_in_a_readable_catalog(self):
        listed = mock.Mock(returncode=0, stdout=self.AGY_MODELS_OUTPUT)
        carbon_only = mock.Mock(
            returncode=0,
            stdout="gemini-4-carbon-high\tGemini Carbon (High)\n",
        )
        with mock.patch.object(
            self.model_resolution.shutil, "which", return_value="/usr/local/bin/agy"
        ):
            with mock.patch.object(
                self.model_resolution.subprocess, "run", return_value=listed
            ):
                self.model_resolution.check_agy_ready("gemini-4-neon")
            with mock.patch.object(
                self.model_resolution.subprocess, "run", return_value=carbon_only
            ):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "does not list 'gemini-4-neon'",
                ):
                    self.model_resolution.check_agy_ready("gemini-4-neon")

    def test_shared_agy_cli_primitives_are_canonical(self):
        self.assertEqual(
            self.model_resolution.agy_model_args("gemini-4-neon", "high"),
            ["--model", "gemini-4-neon", "--effort", "high"],
        )
        self.assertEqual(
            self.model_resolution.agy_prompt_arg("--model looks like a flag"),
            "--print=--model looks like a flag",
        )
        self.assertEqual(
            self.model_resolution.AGY_HEADLESS_ARGS,
            (
                "--output-format",
                "stream-json",
                "--print-timeout",
                "0",
                "--dangerously-skip-permissions",
            ),
        )

    def test_role_policy_threads_agy_catalog_and_same_as(self):
        policy = self.model_resolution.resolve_role_execution_policy(
            {
                "epic_planner": "neon",
                "implementation_worker": "helium xhigh",
                "critic": "same as epic_planner",
            },
            agy_models=self.AGY_CATALOG,
        )
        self.assertEqual(policy["roles"]["epic_planner"]["runtime"], "agy")
        self.assertEqual(policy["roles"]["epic_planner"]["effort"], "high")
        self.assertEqual(
            policy["roles"]["implementation_worker"]["model"],
            "gemini-helium",
        )
        self.assertEqual(policy["roles"]["critic"]["source"], "same_as:epic_planner")

    def test_natural_grok_harness_names_default_to_grok_46(self):
        for phrase in (
            "grok high",
            "Grok CLI medium",
            "Grok Build low",
            "Grok 4.6 high",
            "Grok CLI 4.6 medium",
            "Grok Build 4.6 low",
        ):
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(
                    phrase,
                    grok_models=["grok-4.6", "grok-4.5"],
                )

                self.assertEqual(resolved.runtime, "grok")
                self.assertEqual(resolved.model, "grok-4.6")
                self.assertEqual(resolved.model_source, "default")

    def test_natural_grok_build_refuses_non_46_numeric_versions(self):
        for phrase in (
            "Grok Build 2.5 high",
            "Grok Build version 4.5 medium",
            "Grok Build v3 high",
            "Grok Build model 2.5 high",
        ):
            with self.subTest(phrase=phrase):
                with self.assertRaisesRegex(
                    self.model_resolution.ModelResolutionError,
                    "unsupported numeric version",
                ):
                    self.model_resolution.resolve_execution_phrase(
                        phrase,
                        grok_models=["grok-4.6", "grok-4.5"],
                    )

    def test_natural_grok_ignores_unrelated_later_numbers(self):
        for phrase, effort in (
            ("Grok Build high for 2 reviewers", "high"),
            ("Grok CLI medium with 3 passes", "medium"),
            ("Grok high in 2026", "high"),
            ("Grok Build 4.6 low for 2 reviewers", "low"),
        ):
            with self.subTest(phrase=phrase):
                resolved = self.model_resolution.resolve_execution_phrase(
                    phrase,
                    grok_models=["grok-4.6", "grok-4.5"],
                )

                self.assertEqual(resolved.model, "grok-4.6")
                self.assertEqual(resolved.effort, effort)

    def test_explicit_grok_slug_stays_exact(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "grok-build high",
            grok_models=["grok-build", "grok-4.6", "grok-4.5"],
        )

        self.assertEqual(resolved.model, "grok-build")
        self.assertEqual(resolved.model_source, "explicit")

    def test_explicit_grok_45_slug_stays_exact(self):
        resolved = self.model_resolution.resolve_execution_phrase(
            "grok-4.5 high",
            grok_models=["grok-4.6", "grok-4.5"],
        )

        self.assertEqual(resolved.model, "grok-4.5")
        self.assertEqual(resolved.model_source, "explicit")

    def test_grok_catalog_models_reject_efforts_outside_cli_catalog(self):
        for model in ("grok-4.6", "grok-4.5"):
            for effort in ("xhigh", "max", "ultra"):
                with self.subTest(model=model, effort=effort):
                    with self.assertRaisesRegex(
                        self.model_resolution.ModelResolutionError,
                        "supports only: high, low, medium",
                    ):
                        self.model_resolution.resolve_execution_phrase(
                            f"{model} {effort}",
                            grok_models=["grok-4.6", "grok-4.5"],
                        )

    def test_role_policy_defaults_to_long_run_monitoring_and_allows_same_as(self):
        policy = self.model_resolution.resolve_role_execution_policy(
            {
                "epic_planner": "claude opus 4.7 xhigh",
                "implementation_worker": "codex gpt-6-sol xhigh",
                "repair_worker": "same as implementation",
                "critic": "codex gpt 5.4 mini xhigh",
            },
            codex_models=["gpt-6-sol", "gpt-5.4-mini"],
        )

        self.assertEqual(policy["poll_seconds"], 180)
        self.assertEqual(policy["quiet_floor_seconds"], 900)
        self.assertEqual(policy["stuck_floor_seconds"], 1800)
        self.assertEqual(policy["max_runtime_seconds"], 7200)
        self.assertEqual(
            policy["roles"]["repair_worker"]["model"],
            policy["roles"]["implementation_worker"]["model"],
        )
        self.assertEqual(
            policy["roles"]["repair_worker"]["source"],
            "same_as:implementation_worker",
        )
        self.assertIn("execution_sha256", policy)

    def test_role_policy_accepts_claude_fable_for_auto_mode_roles(self):
        policy = self.model_resolution.resolve_role_execution_policy(
            {
                "epic_planner": "claude fable 5.1 high",
                "implementation_worker": "codex gpt-6-sol xhigh",
                "critic": "codex gpt 5.4 mini xhigh",
            },
            codex_models=["gpt-6-sol", "gpt-5.4-mini"],
        )

        self.assertEqual(policy["roles"]["epic_planner"]["runtime"], "claude")
        self.assertEqual(policy["roles"]["epic_planner"]["model"], "claude-fable-5-1")
        self.assertEqual(policy["roles"]["epic_planner"]["effort"], "high")

    def test_arch_policy_file_threads_kimi_catalog_and_default_effort(self):
        with tempfile.TemporaryDirectory() as td:
            policy_path = Path(td) / "policy.json"
            policy_path.write_text(
                json.dumps(
                    {
                        "roles": {
                            "epic_planner": "kimi k3",
                            "implementation_worker": "kimi code high",
                            "critic": "same as epic_planner",
                        },
                        "kimi_models": ["kimi-code/k3"],
                    }
                ),
                encoding="utf-8",
            )

            policy = self.run_arch_epic._policy_from_file(policy_path)

        self.assertEqual(policy["roles"]["epic_planner"]["runtime"], "kimi")
        self.assertEqual(policy["roles"]["epic_planner"]["effort"], "max")
        self.assertEqual(
            policy["roles"]["epic_planner"]["effort_source"],
            "model_default",
        )
        self.assertEqual(
            policy["roles"]["implementation_worker"]["effort"],
            "high",
        )
        self.assertEqual(policy["roles"]["critic"]["source"], "same_as:epic_planner")

    def test_codex_worker_command_is_resumable_and_hook_suppressed(self):
        argv = self.run_arch_epic._codex_worker_argv(
            Path("/repo"),
            "gpt-6-sol",
            "ultra",
            Path("/tmp/final.json"),
            "Do work.",
        )

        self.assertIn("--disable", argv)
        self.assertIn("codex_hooks", argv)
        self.assertIn("--dangerously-bypass-approvals-and-sandbox", argv)
        self.assertNotIn("--ephemeral", argv)
        self.assertIn("--model", argv)
        self.assertIn("gpt-6-sol", argv)
        self.assertIn('model_reasoning_effort="ultra"', argv)

    def test_codex_resume_retains_astra_model_and_effort(self):
        for model in ["gpt-6.3-astra", "gpt-6.2-astra"]:
            args = self.run_arch_epic._codex_worker_resume_argv(
                "thread-1", {"model": model, "effort": "ultra"}, Path("out.json"), "Continue."
            )
            self.assertEqual(args[:8], [
                "codex", "exec", "resume", "thread-1", "--model", model,
                "-c", 'model_reasoning_effort="ultra"'
            ])
        for other in ["gpt-6.2-sol", "fugu-ultra"]:
            self.assertEqual(self.model_resolution.astra_resume_args(other, "xhigh"), [])

    def test_shared_kimi_cli_primitives_are_canonical(self):
        self.assertEqual(
            self.model_resolution.KIMI_EFFORT_ENV,
            "KIMI_MODEL_THINKING_EFFORT",
        )
        self.assertEqual(
            self.model_resolution.KIMI_NO_AUTO_UPDATE_ENV,
            "KIMI_CODE_NO_AUTO_UPDATE",
        )
        self.assertEqual(
            self.model_resolution.kimi_model_args("kimi-code/k3"),
            ["-m", "kimi-code/k3"],
        )

    def test_codex_worker_command_uses_profile_for_fugu_default_effort(self):
        argv = self.run_arch_epic._codex_worker_argv(
            Path("/repo"),
            "fugu-ultra",
            "xhigh",
            Path("/tmp/final.json"),
            "Do work.",
            codex_profile="fugu-ultra",
        )

        self.assertIn("-p", argv)
        self.assertIn("fugu-ultra", argv)
        self.assertNotIn("--model", argv)
        self.assertNotIn('model_reasoning_effort="xhigh"', argv)

    def test_codex_worker_command_can_override_fugu_profile_effort(self):
        argv = self.run_arch_epic._codex_worker_argv(
            Path("/repo"),
            "fugu-ultra",
            "high",
            Path("/tmp/final.json"),
            "Do work.",
            codex_profile="fugu-ultra",
        )

        self.assertIn("-p", argv)
        self.assertIn("fugu-ultra", argv)
        self.assertNotIn("--model", argv)
        self.assertIn('model_reasoning_effort="high"', argv)

    def test_codex_critic_command_is_ephemeral_and_hook_suppressed(self):
        argv = self.run_arch_epic._codex_critic_argv(
            Path("/repo"),
            "gpt-5.4-mini",
            "xhigh",
            Path("/tmp/schema.json"),
            Path("/tmp/verdict.json"),
            "Return JSON.",
        )

        self.assertIn("--ephemeral", argv)
        self.assertIn("--disable", argv)
        self.assertIn("codex_hooks", argv)
        self.assertIn("--model", argv)
        self.assertIn("gpt-5.4-mini", argv)
        self.assertIn("--output-schema", argv)
        self.assertIn("--dangerously-bypass-approvals-and-sandbox", argv)

    def test_codex_critic_command_uses_profile_for_fugu(self):
        argv = self.run_arch_epic._codex_critic_argv(
            Path("/repo"),
            "fugu-ultra",
            "xhigh",
            Path("/tmp/schema.json"),
            Path("/tmp/verdict.json"),
            "Return JSON.",
            codex_profile="fugu-ultra",
        )

        self.assertIn("--ephemeral", argv)
        self.assertIn("-p", argv)
        self.assertIn("fugu-ultra", argv)
        self.assertNotIn("--model", argv)
        self.assertNotIn('model_reasoning_effort="xhigh"', argv)

    def test_claude_commands_pin_model_and_effort(self):
        worker_argv = self.run_arch_epic._claude_worker_argv(
            "claude-opus-4-7",
            "xhigh",
            "Do work.",
        )
        critic_argv = self.run_arch_epic._claude_critic_argv(
            "claude-sonnet-4-6",
            "high",
            '{"type":"object"}',
            "Return JSON.",
        )

        self.assertIn("--settings", worker_argv)
        self.assertIn('{"disableAllHooks":true}', worker_argv)
        self.assertIn("stream-json", worker_argv)
        self.assertEqual(
            worker_argv[worker_argv.index("stream-json") + 1],
            "--verbose",
        )
        self.assertIn("--include-partial-messages", worker_argv)
        self.assertIn("--include-hook-events", worker_argv)
        self.assertIn("--model", worker_argv)
        self.assertIn("claude-opus-4-7", worker_argv)
        self.assertIn("--effort", worker_argv)
        self.assertIn("xhigh", worker_argv)
        self.assertIn("--json-schema", critic_argv)
        self.assertIn("stream-json", critic_argv)
        self.assertEqual(
            critic_argv[critic_argv.index("stream-json") + 1],
            "--verbose",
        )
        self.assertIn("claude-sonnet-4-6", critic_argv)

    def test_kimi_worker_command_pins_model_effort_and_exact_resume(self):
        prompt = "Implement this exact scope."
        argv = self.run_arch_epic._kimi_worker_argv(
            "kimi-code/k3",
            "medium",
            prompt,
            session_id="session_abc123",
        )

        self.assertEqual(argv[0], "env")
        self.assertIn("KIMI_CODE_NO_AUTO_UPDATE=1", argv)
        self.assertIn("KIMI_MODEL_THINKING_EFFORT=medium", argv)
        self.assertEqual(argv[argv.index("-m") + 1], "kimi-code/k3")
        self.assertEqual(argv[argv.index("-r") + 1], "session_abc123")
        self.assertEqual(argv[argv.index("-p") + 1], prompt)
        self.assertEqual(argv[argv.index("--output-format") + 1], "stream-json")
        self.assertNotIn("--cwd", argv)

    def test_kimi_critic_command_carries_inline_schema_prompt(self):
        prompt = self.run_arch_epic._prompt_with_schema(
            "Review this.",
            {"type": "object", "required": ["verdict"]},
        )
        argv = self.run_arch_epic._kimi_critic_argv(
            "kimi-code/k3",
            "max",
            prompt,
        )

        self.assertEqual(argv[argv.index("-p") + 1], prompt)
        self.assertIn("## JSON Schema", prompt)
        self.assertNotIn("-r", argv)

    def test_kimi_parser_collects_assistant_text_and_resume_hint(self):
        stream = "\n".join(
            [
                "not json",
                json.dumps({"role": "assistant", "content": "hello "}),
                json.dumps({"role": "assistant", "content": "world"}),
                json.dumps(
                    {
                        "role": "meta",
                        "type": "session.resume_hint",
                        "session_id": "session_xyz",
                        "command": "kimi -r session_xyz",
                    }
                ),
            ]
        )

        final = self.run_arch_epic._parse_kimi_final_json(stream)

        self.assertEqual(final["result"], "hello world")
        self.assertEqual(final["session_id"], "session_xyz")
        self.assertEqual(
            self.run_arch_epic._parse_kimi_session_id(stream),
            "session_xyz",
        )

    def test_kimi_parser_rejects_errors_and_empty_assistant_output(self):
        cases = [
            json.dumps(
                {
                    "role": "meta",
                    "type": "session.resume_hint",
                    "session_id": "session_only",
                }
            ),
            "\n".join(
                [
                    json.dumps({"role": "assistant", "content": "partial"}),
                    json.dumps({"role": "error", "content": "failed"}),
                ]
            ),
            json.dumps({"role": "assistant", "content": "   "}),
        ]
        for stream in cases:
            with self.subTest(stream=stream):
                self.assertIsNone(
                    self.run_arch_epic._parse_kimi_final_json(stream)
                )

    def test_grok_parser_requires_nonempty_text_and_rejects_errors(self):
        session_only = json.dumps({"type": "end", "sessionId": "grok-session"})
        explicit_error = "\n".join(
            [
                json.dumps({"type": "text", "data": "partial"}),
                json.dumps({"type": "error", "error": "failed"}),
            ]
        )
        success = "\n".join(
            [
                json.dumps({"type": "text", "data": "done"}),
                json.dumps({"type": "end", "sessionId": "grok-session"}),
            ]
        )
        nonterminal_session = "\n".join(
            [
                json.dumps(
                    {
                        "type": "text",
                        "data": "done",
                        "sessionId": "not-authoritative",
                    }
                ),
                json.dumps({"type": "end"}),
            ]
        )

        self.assertIsNone(self.run_arch_epic._parse_grok_final_json(session_only))
        self.assertIsNone(self.run_arch_epic._parse_grok_final_json(explicit_error))
        self.assertEqual(
            self.run_arch_epic._parse_grok_final_json(success),
            {
                "type": "grok_result",
                "result": "done",
                "session_id": "grok-session",
            },
        )
        self.assertIsNone(
            self.run_arch_epic._parse_grok_final_json(nonterminal_session)[
                "session_id"
            ]
        )

    def test_critic_spawn_parser_accepts_kimi_runtime(self):
        parser = self.run_arch_epic._build_parser()
        args = parser.parse_args(
            [
                "critic-spawn",
                "--epic-doc",
                "/tmp/epic.md",
                "--sub-plan-name",
                "one",
                "--sub-plan-doc-path",
                "/tmp/sub-plan.md",
                "--prompt-file",
                "/tmp/prompt.md",
                "--schema-file",
                "/tmp/schema.json",
                "--model",
                "kimi-code/k3",
                "--effort",
                "max",
                "--runtime",
                "kimi",
            ]
        )

        self.assertEqual(args.runtime, "kimi")

    def test_kimi_worker_finalization_persists_result_and_session(self):
        with tempfile.TemporaryDirectory() as td:
            try_dir = Path(td) / "workers" / "implementation_worker" / "one" / "try-1"
            try_dir.mkdir(parents=True)
            final_path = try_dir / "stdout.final.json"
            (try_dir / "metadata.json").write_text(
                json.dumps(
                    {
                        "runtime": "kimi",
                        "role": "implementation_worker",
                        "sub_plan_name": "one",
                        "final_path": str(final_path),
                        "input_session_id": None,
                    }
                ),
                encoding="utf-8",
            )
            (try_dir / "events.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps({"role": "assistant", "content": "complete"}),
                        json.dumps(
                            {
                                "role": "meta",
                                "type": "session.resume_hint",
                                "session_id": "session_final",
                            }
                        ),
                    ]
                ),
                encoding="utf-8",
            )

            session_id = self.run_arch_epic._finalize_worker_try_dir(try_dir)
            final = json.loads(final_path.read_text(encoding="utf-8"))

        self.assertEqual(session_id, "session_final")
        self.assertEqual(final["result"], "complete")

    def test_kimi_worker_finalization_requires_new_resume_hint(self):
        with tempfile.TemporaryDirectory() as td:
            try_dir = Path(td) / "workers" / "implementation_worker" / "one" / "try-2"
            try_dir.mkdir(parents=True)
            (try_dir / "metadata.json").write_text(
                json.dumps(
                    {
                        "runtime": "kimi",
                        "role": "implementation_worker",
                        "sub_plan_name": "one",
                        "final_path": str(try_dir / "stdout.final.json"),
                        "input_session_id": "session_previous",
                    }
                ),
                encoding="utf-8",
            )
            (try_dir / "events.jsonl").write_text(
                json.dumps({"role": "assistant", "content": "complete"}),
                encoding="utf-8",
            )

            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(
                SystemExit
            ) as raised:
                self.run_arch_epic._finalize_worker_try_dir(try_dir)

            receipt = (try_dir / "session_id.txt").read_text(encoding="utf-8")

        self.assertEqual(raised.exception.code, 4)
        self.assertEqual(receipt, "UNRECOVERABLE\n")

    def test_kimi_critic_finalization_extracts_json_verdict(self):
        with tempfile.TemporaryDirectory() as td:
            critic_dir = Path(td) / "critic"
            critic_dir.mkdir()
            final_path = critic_dir / "stdout.final.json"
            verdict_path = critic_dir / "verdict.json"
            (critic_dir / "metadata.json").write_text(
                json.dumps(
                    {
                        "runtime": "kimi",
                        "final_path": str(final_path),
                        "verdict_path": str(verdict_path),
                    }
                ),
                encoding="utf-8",
            )
            (critic_dir / "events.jsonl").write_text(
                json.dumps(
                    {
                        "role": "assistant",
                        "content": '{"verdict":"PASS","findings":[]}',
                    }
                ),
                encoding="utf-8",
            )

            returned_path = self.run_arch_epic._finalize_critic_run_dir(critic_dir)
            verdict = json.loads(verdict_path.read_text(encoding="utf-8"))

        self.assertEqual(returned_path, verdict_path)
        self.assertEqual(verdict, {"findings": [], "verdict": "PASS"})

    def test_kimi_worker_dispatch_uses_target_repo_as_subprocess_cwd(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            run_dir = base / "run"
            run_dir.mkdir()
            target_repo = base / "target"
            target_repo.mkdir()
            prompt_path = base / "prompt.md"
            prompt_path.write_text("Implement.", encoding="utf-8")
            (run_dir / "state.json").write_text(
                json.dumps(
                    {
                        "auto_execution": {
                            "roles": {
                                "implementation_worker": {
                                    "runtime": "kimi",
                                    "model": "kimi-code/k3",
                                    "effort": "max",
                                }
                            }
                        },
                        "latest_worker_attempts": {},
                    }
                ),
                encoding="utf-8",
            )
            with mock.patch.object(
                self.run_arch_epic,
                "_run_subprocess",
                return_value=(0, ""),
            ) as run, contextlib.redirect_stdout(io.StringIO()):
                code = self.run_arch_epic._run_worker(
                    run_dir=run_dir,
                    target_repo=target_repo,
                    role="implementation_worker",
                    sub_plan_name="one",
                    prompt_file=prompt_path,
                    try_k=1,
                    run_mode="detached",
                )

        self.assertEqual(code, 0)
        self.assertEqual(
            Path(run.call_args.kwargs["cwd"]).resolve(),
            target_repo.resolve(),
        )
        self.assertTrue(run.call_args.kwargs["detached"])
        self.assertIn("kimi", run.call_args.args[0])

    def test_kimi_auto_critic_dispatch_uses_target_repo_as_subprocess_cwd(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            run_dir = base / "run"
            run_dir.mkdir()
            target_repo = base / "target"
            target_repo.mkdir()
            prompt_path = base / "prompt.md"
            prompt_path.write_text("Review.", encoding="utf-8")
            schema_path = base / "schema.json"
            schema_path.write_text('{"type":"object"}', encoding="utf-8")
            (run_dir / "state.json").write_text(
                json.dumps(
                    {
                        "auto_execution": {
                            "roles": {
                                "critic": {
                                    "runtime": "kimi",
                                    "model": "kimi-code/k3",
                                    "effort": "max",
                                }
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            args = self.run_arch_epic.argparse.Namespace(
                run_dir=str(run_dir),
                target_repo=str(target_repo),
                role="critic",
                gate="completion",
                sub_plan_name="one",
                prompt_file=str(prompt_path),
                schema_file=str(schema_path),
                run_mode="detached",
                expected_duration="short",
            )
            with mock.patch.object(
                self.run_arch_epic,
                "_run_subprocess",
                return_value=(0, ""),
            ) as run, contextlib.redirect_stdout(io.StringIO()):
                code = self.run_arch_epic.cmd_auto_critic_spawn(args)
            submitted_prompt = run.call_args.args[0][
                run.call_args.args[0].index("-p") + 1
            ]
            [persisted_prompt_path] = list(
                (run_dir / "critics" / "completion" / "one").glob(
                    "run-*/prompt.kimi.md"
                )
            )
            persisted_prompt = persisted_prompt_path.read_text(encoding="utf-8")
            self.assertEqual(persisted_prompt, submitted_prompt)
            self.assertIn("## JSON Schema", persisted_prompt)

        self.assertEqual(code, 0)
        self.assertEqual(
            Path(run.call_args.kwargs["cwd"]).resolve(),
            target_repo.resolve(),
        )
        self.assertTrue(run.call_args.kwargs["detached"])
        argv = run.call_args.args[0]
        self.assertIn("kimi", argv)
        self.assertIn("## JSON Schema", argv[argv.index("-p") + 1])

    def test_kimi_standalone_critic_dispatch_uses_orchestrator_root_cwd(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            epic_path = root / "epic.md"
            epic_path.write_text("# Epic", encoding="utf-8")
            sub_plan_path = root / "sub-plan.md"
            sub_plan_path.write_text("# Sub-plan", encoding="utf-8")
            prompt_path = root / "prompt.md"
            prompt_path.write_text("Review.", encoding="utf-8")
            schema_path = root / "schema.json"
            schema_path.write_text('{"type":"object"}', encoding="utf-8")
            parser = self.run_arch_epic._build_parser()
            args = parser.parse_args(
                [
                    "critic-spawn",
                    "--epic-doc",
                    str(epic_path),
                    "--sub-plan-name",
                    "one",
                    "--sub-plan-doc-path",
                    str(sub_plan_path),
                    "--prompt-file",
                    str(prompt_path),
                    "--schema-file",
                    str(schema_path),
                    "--model",
                    "kimi-code/k3",
                    "--effort",
                    "max",
                    "--runtime",
                    "kimi",
                    "--orchestrator-root",
                    str(root),
                    "--run-mode",
                    "detached",
                ]
            )
            with mock.patch.object(
                self.run_arch_epic,
                "_run_subprocess",
                return_value=(0, ""),
            ) as run, contextlib.redirect_stdout(io.StringIO()):
                code = args.func(args)
            submitted_prompt = run.call_args.args[0][
                run.call_args.args[0].index("-p") + 1
            ]
            [persisted_prompt_path] = list(
                (root / ".arch_skill" / "arch-epic" / "critics" / "one").glob(
                    "run-*/prompt.kimi.md"
                )
            )
            persisted_prompt = persisted_prompt_path.read_text(encoding="utf-8")
            self.assertEqual(persisted_prompt, submitted_prompt)
            self.assertIn("## JSON Schema", persisted_prompt)

        self.assertEqual(code, 0)
        self.assertEqual(Path(run.call_args.kwargs["cwd"]).resolve(), root.resolve())
        self.assertTrue(run.call_args.kwargs["detached"])
        self.assertIn("kimi", run.call_args.args[0])

    def test_default_auto_monitoring_constants_are_long_running(self):
        self.assertEqual(self.run_arch_epic.DEFAULT_AUTO_POLL_SECONDS, 180)
        self.assertEqual(self.run_arch_epic.DEFAULT_QUIET_FLOOR_SECONDS, 900)
        self.assertEqual(self.run_arch_epic.DEFAULT_STUCK_FLOOR_SECONDS, 1800)
        self.assertEqual(self.run_arch_epic.DEFAULT_CHILD_MAX_RUNTIME_SECONDS, 7200)

    def test_auto_run_mode_detaches_long_worker_roles(self):
        selected = self.run_arch_epic._select_child_run_mode(
            requested="auto",
            expected_duration="auto",
            kind="worker",
            role="epic_planner",
        )

        self.assertEqual(selected, "detached")
        self.assertEqual(
            self.run_arch_epic._select_child_run_mode(
                requested="auto",
                expected_duration="short",
                kind="worker",
                role="epic_planner",
            ),
            "foreground",
        )

    def test_foreground_child_streams_events_and_stderr_while_capturing_stdout(self):
        with tempfile.TemporaryDirectory() as td:
            run_dir = Path(td)
            code, stdout_text = self.run_arch_epic._run_subprocess(
                [
                    sys.executable,
                    "-c",
                    (
                        "import sys; "
                        "print('{\"type\":\"thread.started\",\"thread_id\":\"abc\"}', flush=True); "
                        "print('ERRLINE', file=sys.stderr, flush=True)"
                    ),
                ],
                run_dir / "stream.log",
                run_dir,
            )

            self.assertEqual(code, 0)
            self.assertIn("thread.started", stdout_text)
            self.assertIn("thread.started", (run_dir / "events.jsonl").read_text())
            self.assertIn("ERRLINE", (run_dir / "stderr.log").read_text())
            self.assertIn("[stderr] ERRLINE", (run_dir / "stream.log").read_text())
            self.assertEqual((run_dir / "exit_code").read_text().strip(), "0")

    def test_child_status_uses_quiet_needs_attention_not_hung(self):
        with tempfile.TemporaryDirectory() as td:
            run_dir = Path(td)
            now = 1_800_000_000.0
            start = now - 2_000
            activity = now - 1_000
            (run_dir / "start_ts").write_text(
                "2027-01-15T08:00:00Z",
                encoding="utf-8",
            )
            (run_dir / "child.pid").write_text(f"{os.getpid()}\n", encoding="utf-8")
            (run_dir / "stream.log").write_text("progress\n", encoding="utf-8")
            os.utime(run_dir / "stream.log", (activity, activity))

            status = self.run_arch_epic._child_status(
                run_dir,
                quiet_floor_seconds=900,
                stuck_floor_seconds=1800,
                max_runtime_seconds=7200,
                now=now,
            )

        serialized = json.dumps(status)
        self.assertEqual(status["state"], "quiet")
        self.assertNotIn("hung", serialized.lower())

    def test_auto_init_narrows_gitignore_marker(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "orchestrator"
            root.mkdir()
            epic_doc = root / "docs" / "EPIC_BIG_GOAL_2026-04-26.md"
            epic_doc.parent.mkdir()
            epic_doc.write_text("# Epic\n", encoding="utf-8")
            (root / ".gitignore").write_text(".arch_skill/\n", encoding="utf-8")
            policy_file = root / "policy.json"
            policy_file.write_text(
                json.dumps(
                    {
                        "roles": {
                            "epic_planner": "claude opus 4.7 xhigh",
                            "implementation_worker": "codex gpt-6-sol xhigh",
                            "repair_worker": "same as implementation_worker",
                            "critic": "codex gpt 5.4 mini xhigh",
                        },
                        "codex_models": ["gpt-6-sol", "gpt-5.4-mini"],
                    }
                ),
                encoding="utf-8",
            )
            parser = self.run_arch_epic._build_parser()
            args = parser.parse_args(
                [
                    "auto-init",
                    "--epic-doc",
                    str(epic_doc),
                    "--policy-file",
                    str(policy_file),
                    "--orchestrator-root",
                    str(root),
                ]
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(args.func(args), 0)
            [run_dir] = list((root / ".arch_skill" / "arch-epic" / "auto").glob("*/*"))
            state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
            gitignore = (root / ".gitignore").read_text(encoding="utf-8")

        self.assertIn(".arch_skill/arch-epic/", gitignore)
        self.assertNotIn(".arch_skill/\n", gitignore)
        self.assertEqual(
            state["auto_execution"]["auto_run_dir"],
            str(run_dir.resolve()),
        )


class ArchEpicProcessCleanupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runner = load_module(RUN_ARCH_EPIC_PATH, "arch_epic_cleanup_tests")

    def wait_until(self, predicate, message, timeout=6):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(0.02)
        self.fail(message)

    @staticmethod
    def process_running(pid):
        result = subprocess.run(
            ["ps", "-p", str(pid), "-o", "stat="],
            capture_output=True, text=True, check=False,
        )
        return bool(result.stdout.strip()) and not result.stdout.strip().startswith("Z")

    @contextlib.contextmanager
    def child_case(self, *, detached=False, exit_code=None, output_error=False, hold_handoff=False):
        with tempfile.TemporaryDirectory(prefix="arch-epic-process-test-") as td:
            root = Path(td)
            control = subprocess.Popen(
                [sys.executable, "-c", "import time; time.sleep(60)"],
                start_new_session=True,
            )
            launcher = None
            try:
                listener = (
                    "import json, os, signal, socket, time\n"
                    "from pathlib import Path\n"
                    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                    "sock = socket.socket()\n"
                    "sock.bind(('127.0.0.1', 0))\n"
                    "sock.listen()\n"
                    f"Path({str(root / 'listener.json')!r}).write_text("
                    "json.dumps({'pid': os.getpid(), 'port': sock.getsockname()[1]}))\n"
                    "time.sleep(60)\n"
                )
                command = (
                    "import os, subprocess, sys, time\n"
                    "from pathlib import Path\n"
                    f"Path({str(root / 'worker.pid')!r}).write_text(str(os.getpid()))\n"
                    f"subprocess.Popen([sys.executable, '-c', {listener!r}])\n"
                    f"while not Path({str(root / 'listener.json')!r}).exists(): time.sleep(.01)\n"
                    + ("print('ready', flush=True)\n" if output_error else "os.write(1, b'partial')\n")
                    + ("time.sleep(60)\n" if exit_code is None else f"sys.exit({exit_code})\n")
                )
                invocation = (
                    "import runpy, sys\n"
                    "from pathlib import Path\n"
                    f"runner = runpy.run_path({str(RUN_ARCH_EPIC_PATH)!r})\n"
                    + (
                        "def fail(_line): raise OSError('injected output failure')\n"
                        "runner['_run_subprocess'].__globals__['_classify_event_line'] = fail\n"
                        if output_error else ""
                    )
                    + (
                        "exists = Path.exists\n"
                        "Path.exists = lambda p: False if p.name == 'child.started_at' else exists(p)\n"
                        if hold_handoff else ""
                    )
                    + f"code, _ = runner['_run_subprocess']([sys.executable, '-c', {command!r}], "
                    f"Path({str(root / 'stream.log')!r}), Path({str(root)!r}), detached={detached!r})\n"
                    "sys.exit(code if code >= 0 else 128 - code)\n"
                )
                launcher = subprocess.Popen(
                    [sys.executable, "-c", invocation],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    start_new_session=True,
                )
                self.wait_until(
                    lambda: (root / "listener.json").exists(),
                    "listener did not start",
                )
                listener_info = json.loads((root / "listener.json").read_text())
                self.wait_until(
                    lambda: (root / "child.started_at").exists(),
                    "child identity was not recorded",
                )
                yield root, launcher, control, listener_info
            finally:
                # These PIDs came only from this test's private temp directory.
                # Stop the known groups even when an assertion or timeout fails.
                try:
                    worker_pid = self.runner._read_optional_int(root / "worker.pid")
                    listener_path = root / "listener.json"
                    if listener_path.exists():
                        listener_pid = json.loads(listener_path.read_text())["pid"]
                        if self.process_running(listener_pid):
                            os.kill(listener_pid, signal.SIGKILL)
                    if worker_pid is not None and self.process_running(worker_pid):
                        if os.getpgid(worker_pid) == worker_pid:
                            os.killpg(worker_pid, signal.SIGKILL)
                        else:
                            os.kill(worker_pid, signal.SIGKILL)
                    owner_pid = self.runner._read_optional_int(root / "child.pid")
                    if owner_pid is not None and self.process_running(owner_pid):
                        os.kill(owner_pid, signal.SIGTERM)
                        self.wait_until(lambda: not self.process_running(owner_pid), "test runner did not stop")
                finally:
                    for proc in (launcher, control):
                        if proc is None:
                            continue
                        if proc.poll() is None:
                            os.killpg(proc.pid, signal.SIGKILL)
                        proc.communicate(timeout=5)

    def assert_resources_stopped(self, root, control, listener):
        for pid in (
            int((root / "worker.pid").read_text()), listener["pid"],
            int((root / "child.pid").read_text()),
        ):
            self.wait_until(lambda: not self.process_running(pid), f"owned PID {pid} survived")
        with socket.socket() as probe:
            probe.settimeout(0.1)
            self.assertNotEqual(probe.connect_ex(("127.0.0.1", listener["port"])), 0)
        self.assertIsNone(control.poll(), "unrelated control process was stopped")

    def test_completion_cleans_descendants_and_preserves_exit_and_partial_output(self):
        for detached in (False, True):
            for code in (0, 7):
                with self.subTest(detached=detached, code=code), self.child_case(
                    detached=detached, exit_code=code,
                ) as (root, launcher, control, listener):
                    launcher.communicate(timeout=8)
                    self.wait_until(lambda: (root / "exit_code").exists(), "missing exit status")
                    self.assertEqual(int((root / "exit_code").read_text()), code)
                    self.assertEqual((root / "events.jsonl").read_text(), "partial")
                    self.assertEqual(launcher.returncode, 0 if detached else code)
                    self.assert_resources_stopped(root, control, listener)

    def test_foreground_output_exception_cleans_descendants(self):
        with self.child_case(output_error=True) as (root, launcher, control, listener):
            _, stderr = launcher.communicate(timeout=8)
            self.assertNotEqual(launcher.returncode, 0)
            self.assertIn(b"injected output failure", stderr)
            self.assert_resources_stopped(root, control, listener)

    def test_fast_exit_without_start_identity_preserves_output_and_status(self):
        def exited_before_lookup(pid):
            self.wait_until(lambda: not self.process_running(pid), "fast child did not exit")
            return None

        for expected_code in (0, 7):
            with self.subTest(code=expected_code), tempfile.TemporaryDirectory(
                prefix="arch-epic-process-test-"
            ) as td:
                root = Path(td)
                with mock.patch.object(
                    self.runner, "_process_started_at", side_effect=exited_before_lookup,
                ):
                    code, output = self.runner._run_subprocess(
                        [sys.executable, "-c", f"import sys; print('fast output'); sys.exit({expected_code})"],
                        root / "stream.log", root,
                    )
                self.assertEqual(code, expected_code)
                self.assertEqual(output, "fast output\n")
                self.assertEqual((root / "events.jsonl").read_text(), output)
                self.assertEqual(int((root / "exit_code").read_text()), expected_code)
                self.assertFalse((root / "child.started_at").exists())
                self.assertFalse(self.process_running(int((root / "child.pid").read_text())))

    def test_foreground_cancellation_cleans_descendants_and_preserves_signal_exit(self):
        for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            with self.subTest(signum=signum), self.child_case() as (
                root, launcher, control, listener,
            ):
                launcher.send_signal(signum)
                launcher.communicate(timeout=8)
                self.assertEqual(launcher.returncode, -signum)
                self.assert_resources_stopped(root, control, listener)

    def test_detached_terminate_cleans_descendants(self):
        with self.child_case(detached=True) as (root, launcher, control, listener):
            launcher.communicate(timeout=8)
            args = self.runner._build_parser().parse_args([
                "child-terminate", "--try-dir", str(root), "--reason", "test cancellation",
            ])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(args.func(args), 0)
            self.assert_resources_stopped(root, control, listener)

    def test_cancellation_before_detached_handoff_cleans_descendants(self):
        with self.child_case(detached=True, hold_handoff=True) as (
            root, launcher, control, listener,
        ):
            launcher.terminate()
            launcher.communicate(timeout=8)
            self.assertEqual(launcher.returncode, -signal.SIGTERM)
            self.assert_resources_stopped(root, control, listener)

    def test_foreground_terminate_cleans_descendants(self):
        with self.child_case() as (root, launcher, control, listener):
            args = self.runner._build_parser().parse_args([
                "child-terminate", "--try-dir", str(root), "--reason", "test cancellation",
            ])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(args.func(args), 0)
            launcher.communicate(timeout=8)
            self.assertEqual(launcher.returncode, 128 + signal.SIGTERM)
            self.assert_resources_stopped(root, control, listener)

    def test_terminate_refuses_missing_or_stale_process_identity(self):
        with self.child_case(detached=True) as (root, launcher, control, listener):
            launcher.communicate(timeout=8)
            (root / "child.pid").write_text(str(control.pid))
            args = self.runner._build_parser().parse_args([
                "child-terminate", "--try-dir", str(root), "--reason", "stale test",
            ])
            try:
                for identity in ("stale process start time\n", None):
                    with self.subTest(identity=identity):
                        if identity is None:
                            (root / "child.started_at").unlink()
                        else:
                            (root / "child.started_at").write_text(identity)
                        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                            args.func(args)
                        self.assertIsNone(control.poll())
                        self.assertTrue(self.process_running(listener["pid"]))
            finally:
                heartbeat = json.loads((root / "heartbeat.json").read_text())
                (root / "child.pid").write_text(str(heartbeat["pid"]))

    def test_detached_missing_command_preserves_shell_exit_code(self):
        with tempfile.TemporaryDirectory(prefix="arch-epic-process-test-") as td:
            root = Path(td)
            code, _ = self.runner._run_subprocess(
                [str(root / "missing-command")], root / "stream.log", root,
                detached=True,
            )
            self.assertEqual(code, 0)
            self.assertEqual((root / "exit_code").read_text().strip(), "127")
            pid = int((root / "child.pid").read_text())
            self.wait_until(lambda: not self.process_running(pid), "failed runner survived")



class ArchEpicAgyRunnerTests(unittest.TestCase):
    """Antigravity CLI (agy) worker and critic plumbing, built from captured agy 1.3.4 output."""

    SID = "91471704-c967-418f-abe9-70faf64b9a19"
    CRITIC_SID = "3992b4d6-17a7-4399-a5f9-8be8bd6af32e"
    INIT = (
        '{"event":"init","conversation_id":"91471704-c967-418f-abe9-70faf64b9a19",'
        '"init":{"model":"gemini-4-argon","permission_mode":"always-proceed"}}'
    )
    STEP = (
        '{"event":"step_update","step_update":{"conversation_id":'
        '"91471704-c967-418f-abe9-70faf64b9a19","step_index":1,"state":"ACTIVE",'
        '"step_type":"agent_response","text_delta":"PONG"}}'
    )
    RESULT = (
        '{"event":"result","result":{"conversation_id":'
        '"91471704-c967-418f-abe9-70faf64b9a19","status":"SUCCESS",'
        '"response":"PONG\\n","duration_seconds":4.196386,"num_turns":1}}'
    )
    FRESH_SUCCESS = "\n".join([INIT, STEP, RESULT]) + "\n"
    CRITIC_SCHEMA = "\n".join(
        [
            '{"event":"init","conversation_id":"3992b4d6-17a7-4399-a5f9-8be8bd6af32e",'
            '"init":{"model":"gemini-4-argon"}}',
            '{"event":"step_update","step_update":{"conversation_id":'
            '"3992b4d6-17a7-4399-a5f9-8be8bd6af32e","step_index":2,"state":"DONE",'
            '"step_type":"finish","duration_seconds":0.025832}}',
            '{"event":"result","result":{"conversation_id":'
            '"3992b4d6-17a7-4399-a5f9-8be8bd6af32e","status":"SUCCESS","response":'
            '"{\\"reason\\":\\"2 + 2 equals 4.\\",\\"toolAction\\":\\"Finishing with '
            'verdict\\",\\"toolSummary\\":\\"Provide verdict on 2+2=4\\",\\"verdict\\":'
            '\\"APPROVE\\"}\\n","num_turns":1,"structured_output":{"reason":'
            '"2 + 2 equals 4.","verdict":"APPROVE"}}}',
        ]
    ) + "\n"
    INVALID_EFFORT = (
        '{"event":"result","result":{"conversation_id":"","status":"ERROR",'
        '"response":"","error":"invalid model selection (--model \\"gemini-4-argon\\" '
        '--effort \\"max\\"): gemini-4-argon has no \\"max\\" effort (available: low, '
        'medium, high)","duration_seconds":0,"num_turns":0}}\n'
    )
    INVALID_MODEL = "\n".join(
        [
            'error: invalid model selection (--model "gemini-9-nope" --effort ""): model '
            "gemini-9-nope is not recognized as a known model or custom model in settings",
            "Available models:",
            "  Gemini 4 Argon (High)",
            '{"event":"result","result":{"conversation_id":"","status":"ERROR",'
            '"response":"","error":"invalid model selection (--model \\"gemini-9-nope\\" '
            '--effort \\"\\"): model gemini-9-nope is not recognized"}}',
        ]
    ) + "\n"
    # `agy --conversation <unknown id>` exits 0 with SUCCESS under a brand-new
    # conversation id; only stderr warns `conversation "<id>" not found`.
    UNKNOWN_CONVERSATION_ID = "00000000-0000-4000-8000-000000000000"
    UNKNOWN_CONVERSATION_RESUME = "\n".join(
        [
            '{"event":"init","conversation_id":"55832817-36a3-4fff-ae28-3f09a788bd98",'
            '"init":{"model":"gemini-4-argon"}}',
            '{"event":"result","result":{"conversation_id":'
            '"55832817-36a3-4fff-ae28-3f09a788bd98","status":"SUCCESS",'
            '"response":"OK\\n","num_turns":1}}',
        ]
    ) + "\n"

    @classmethod
    def setUpClass(cls):
        cls.runner = load_module(RUN_ARCH_EPIC_PATH, "arch_epic_agy_runner_tests")


    def test_agy_preflight_stops_a_signed_out_launch_loudly(self):
        error = self.runner.ModelResolutionError("agy is installed but not signed in")
        with mock.patch.object(
            self.runner, "check_agy_ready", side_effect=error
        ) as ready, contextlib.redirect_stderr(io.StringIO()) as stderr:
            with self.assertRaises(SystemExit) as raised:
                self.runner._agy_preflight("gemini-4-argon")
        ready.assert_called_once_with("gemini-4-argon")
        self.assertNotEqual(raised.exception.code, 0)
        self.assertIn("not signed in", stderr.getvalue())
    def _result_line(self, **result):
        return json.dumps({"event": "result", "result": result})

    def _child_dir(self, root: Path, metadata: dict, stdout_text: str) -> Path:
        child_dir = root / "workers" / "implementation_worker" / "one" / "try-1"
        child_dir.mkdir(parents=True)
        metadata = {
            "final_path": str(child_dir / "stdout.final.json"),
            "verdict_path": str(child_dir / "verdict.json"),
            **metadata,
        }
        (child_dir / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")
        (child_dir / "events.jsonl").write_text(stdout_text, encoding="utf-8")
        return child_dir

    def test_agy_worker_command_runs_print_mode_and_resumes_exact_conversation(self):
        prompt = "--model looks like a flag; implement this exact scope."
        fresh = self.runner._agy_worker_argv("gemini-4-argon", "high", prompt)
        resumed = self.runner._agy_worker_argv(
            "gemini-4-argon",
            "high",
            prompt,
            session_id=self.SID,
        )

        self.assertEqual(
            fresh,
            [
                "agy",
                "--print=" + prompt,
                "--model",
                "gemini-4-argon",
                "--effort",
                "high",
                "--output-format",
                "stream-json",
                "--print-timeout",
                "0",
                "--dangerously-skip-permissions",
            ],
        )
        self.assertEqual(resumed, fresh + ["--conversation", self.SID])
        for argv in (fresh, resumed):
            for banned in ("-c", "--continue", "-C", "--cwd", "--json-schema", "-p"):
                self.assertNotIn(banned, argv)

    def test_agy_critic_command_uses_native_schema_flag_with_plain_prompt(self):
        argv = self.runner._agy_critic_argv(
            "gemini-4-argon",
            "medium",
            Path("/tmp/epic-verdict-schema.json"),
            "Review this.",
        )

        self.assertEqual(argv[1], "--print=Review this.")
        self.assertEqual(
            argv[argv.index("--json-schema") + 1],
            "/tmp/epic-verdict-schema.json",
        )
        self.assertEqual(argv[argv.index("--output-format") + 1], "stream-json")
        self.assertIn("--dangerously-skip-permissions", argv)
        self.assertNotIn("--conversation", argv)

    def test_agy_parser_reads_init_session_and_success_response(self):
        self.assertEqual(
            self.runner._parse_agy_final_json(self.FRESH_SUCCESS),
            {
                "type": "agy_result",
                "result": "PONG\n",
                "session_id": self.SID,
                "structured_output": None,
            },
        )
        self.assertEqual(self.runner._parse_agy_session_id(self.FRESH_SUCCESS), self.SID)

    def test_agy_parser_takes_verdict_from_structured_output_not_response(self):
        final = self.runner._parse_agy_final_json(self.CRITIC_SCHEMA)

        self.assertEqual(final["session_id"], self.CRITIC_SID)
        self.assertIn("toolAction", final["result"])
        self.assertEqual(
            final["structured_output"],
            {"reason": "2 + 2 equals 4.", "verdict": "APPROVE"},
        )

    def test_agy_parser_rejects_malformed_streams(self):
        cases = {
            "invalid effort": self.INVALID_EFFORT,
            "invalid model": self.INVALID_MODEL,
            "no result event": "\n".join([self.INIT, self.STEP]),
            "no init event": self.RESULT,
            "empty response": "\n".join(
                [
                    self.INIT,
                    self._result_line(
                        conversation_id=self.SID,
                        status="SUCCESS",
                        response=" \n",
                    ),
                ]
            ),
            "result names another conversation": "\n".join(
                [
                    self.INIT,
                    self._result_line(
                        conversation_id="another-conversation",
                        status="SUCCESS",
                        response="PONG\n",
                    ),
                ]
            ),
            "result without conversation id": "\n".join(
                [
                    self.INIT,
                    self._result_line(status="SUCCESS", response="PONG\n"),
                ]
            ),
            "error status with text": "\n".join(
                [
                    self.INIT,
                    self._result_line(
                        conversation_id=self.SID,
                        status="ERROR",
                        response="partial",
                        error="quota exhausted",
                    ),
                ]
            ),
        }
        for name, stream in cases.items():
            with self.subTest(case=name):
                self.assertIsNone(self.runner._parse_agy_final_json(stream))
                self.assertIsNone(self.runner._parse_agy_session_id(stream))

    def test_agy_worker_finalization_persists_result_and_exact_resumed_session(self):
        for input_session_id in (None, self.SID):
            with self.subTest(input_session_id=input_session_id):
                with tempfile.TemporaryDirectory() as td:
                    try_dir = self._child_dir(
                        Path(td),
                        {
                            "runtime": "agy",
                            "role": "implementation_worker",
                            "sub_plan_name": "one",
                            "input_session_id": input_session_id,
                        },
                        self.FRESH_SUCCESS,
                    )
                    session_id = self.runner._finalize_worker_try_dir(try_dir)
                    final = json.loads((try_dir / "stdout.final.json").read_text())
                    receipt = (try_dir / "session_id.txt").read_text()

                self.assertEqual(session_id, self.SID)
                self.assertEqual(receipt, self.SID + "\n")
                self.assertEqual(final["result"], "PONG\n")

    def test_agy_worker_finalization_fails_loudly_with_agy_error_text(self):
        with tempfile.TemporaryDirectory() as td:
            try_dir = self._child_dir(
                Path(td),
                {"runtime": "agy", "input_session_id": None},
                self.INVALID_EFFORT,
            )
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as raised:
                self.runner._finalize_worker_try_dir(try_dir)
            receipt = (try_dir / "session_id.txt").read_text()
            self.assertTrue((try_dir / "events.jsonl").is_file())

        self.assertEqual(raised.exception.code, 3)
        self.assertEqual(receipt, "UNRECOVERABLE\n")
        self.assertIn('gemini-4-argon has no "max" effort', stderr.getvalue())

    def test_agy_worker_resume_refuses_a_new_conversation_in_place_of_the_requested_one(self):
        with tempfile.TemporaryDirectory() as td:
            try_dir = self._child_dir(
                Path(td),
                {"runtime": "agy", "input_session_id": self.UNKNOWN_CONVERSATION_ID},
                self.UNKNOWN_CONVERSATION_RESUME,
            )
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(
                SystemExit
            ) as raised:
                self.runner._finalize_worker_try_dir(try_dir)
            receipt = (try_dir / "session_id.txt").read_text()

        self.assertEqual(raised.exception.code, 4)
        self.assertEqual(receipt, "UNRECOVERABLE\n")

    def test_agy_critic_finalization_writes_structured_output_verdict(self):
        with tempfile.TemporaryDirectory() as td:
            crit_dir = self._child_dir(Path(td), {"runtime": "agy"}, self.CRITIC_SCHEMA)
            verdict_path = self.runner._finalize_critic_run_dir(crit_dir)
            verdict = json.loads(verdict_path.read_text())

        self.assertEqual(verdict, {"reason": "2 + 2 equals 4.", "verdict": "APPROVE"})

    def test_agy_critic_finalization_requires_structured_output(self):
        for name, stream, code in (
            ("plain success without structured_output", self.FRESH_SUCCESS, 5),
            ("error result", self.INVALID_EFFORT, 3),
        ):
            with self.subTest(case=name):
                with tempfile.TemporaryDirectory() as td:
                    crit_dir = self._child_dir(Path(td), {"runtime": "agy"}, stream)
                    with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(
                        SystemExit
                    ) as raised:
                        self.runner._finalize_critic_run_dir(crit_dir)
                    self.assertFalse((crit_dir / "verdict.json").exists())

                self.assertEqual(raised.exception.code, code)

    def test_agy_cli_version_is_read_for_receipts_and_fails_loudly(self):
        with mock.patch.object(
            self.runner.subprocess,
            "run",
            return_value=mock.Mock(returncode=0, stdout="1.3.4\n", stderr=""),
        ) as run:
            self.assertEqual(self.runner._agy_cli_version(), "1.3.4")
        self.assertEqual(run.call_args.args[0], ["agy", "--version"])

        with mock.patch.object(
            self.runner.subprocess,
            "run",
            return_value=mock.Mock(returncode=1, stdout="", stderr="broken"),
        ), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.runner._agy_cli_version()

    def _write_state(self, run_dir: Path, role: str) -> None:
        (run_dir / "state.json").write_text(
            json.dumps(
                {
                    "auto_execution": {
                        "roles": {
                            role: {
                                "runtime": "agy",
                                "model": "gemini-4-argon",
                                "effort": "high",
                            }
                        }
                    },
                    "latest_worker_attempts": {},
                }
            ),
            encoding="utf-8",
        )

    def test_agy_worker_dispatch_runs_from_target_repo_and_records_version(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            run_dir = base / "run"
            run_dir.mkdir()
            target_repo = base / "target"
            target_repo.mkdir()
            prompt_path = base / "prompt.md"
            prompt_path.write_text("Implement.", encoding="utf-8")
            self._write_state(run_dir, "implementation_worker")
            with mock.patch.object(
                self.runner, "_run_subprocess", return_value=(0, "")
            ) as run, mock.patch.object(
                self.runner, "_agy_cli_version", return_value="1.3.4"
            ), mock.patch.object(self.runner, "_agy_preflight"), contextlib.redirect_stdout(io.StringIO()):
                code = self.runner._run_worker(
                    run_dir=run_dir,
                    target_repo=target_repo,
                    role="implementation_worker",
                    sub_plan_name="one",
                    prompt_file=prompt_path,
                    try_k=2,
                    session_id=self.SID,
                    run_mode="detached",
                )
            [metadata_path] = list(run_dir.glob("workers/*/*/try-2/metadata.json"))
            metadata = json.loads(metadata_path.read_text())

        argv = run.call_args.args[0]
        self.assertEqual(code, 0)
        self.assertEqual(Path(run.call_args.kwargs["cwd"]).resolve(), target_repo.resolve())
        self.assertEqual(argv[:2], ["agy", "--print=Implement."])
        self.assertEqual(argv[argv.index("--conversation") + 1], self.SID)
        self.assertEqual(metadata["agy_version"], "1.3.4")
        self.assertEqual(metadata["input_session_id"], self.SID)

    def test_agy_auto_critic_dispatch_passes_schema_file_and_plain_prompt(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            run_dir = base / "run"
            run_dir.mkdir()
            target_repo = base / "target"
            target_repo.mkdir()
            prompt_path = base / "prompt.md"
            prompt_path.write_text("Review.", encoding="utf-8")
            schema_path = base / "schema.json"
            schema_path.write_text('{"type":"object"}', encoding="utf-8")
            self._write_state(run_dir, "critic")
            args = self.runner.argparse.Namespace(
                run_dir=str(run_dir),
                target_repo=str(target_repo),
                role="critic",
                gate="completion",
                sub_plan_name="one",
                prompt_file=str(prompt_path),
                schema_file=str(schema_path),
                run_mode="detached",
                expected_duration="short",
            )
            with mock.patch.object(
                self.runner, "_run_subprocess", return_value=(0, "")
            ) as run, mock.patch.object(
                self.runner, "_agy_cli_version", return_value="1.3.4"
            ), mock.patch.object(self.runner, "_agy_preflight"), contextlib.redirect_stdout(io.StringIO()):
                code = self.runner.cmd_auto_critic_spawn(args)
            [metadata_path] = list(run_dir.glob("critics/completion/one/run-*/metadata.json"))
            metadata = json.loads(metadata_path.read_text())

        argv = run.call_args.args[0]
        self.assertEqual(code, 0)
        self.assertEqual(Path(run.call_args.kwargs["cwd"]).resolve(), target_repo.resolve())
        self.assertEqual(argv[1], "--print=Review.")
        self.assertEqual(
            Path(argv[argv.index("--json-schema") + 1]),
            schema_path.resolve(),
        )
        self.assertNotIn("--conversation", argv)
        self.assertEqual(metadata["agy_version"], "1.3.4")

    def test_agy_standalone_critic_dispatch_uses_orchestrator_root_cwd(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for name, text in (
                ("epic.md", "# Epic"),
                ("sub-plan.md", "# Sub-plan"),
                ("prompt.md", "Review."),
                ("schema.json", '{"type":"object"}'),
            ):
                (root / name).write_text(text, encoding="utf-8")
            args = self.runner._build_parser().parse_args(
                [
                    "critic-spawn",
                    "--epic-doc",
                    str(root / "epic.md"),
                    "--sub-plan-name",
                    "one",
                    "--sub-plan-doc-path",
                    str(root / "sub-plan.md"),
                    "--prompt-file",
                    str(root / "prompt.md"),
                    "--schema-file",
                    str(root / "schema.json"),
                    "--model",
                    "gemini-4-argon",
                    "--effort",
                    "high",
                    "--runtime",
                    "agy",
                    "--orchestrator-root",
                    str(root),
                    "--run-mode",
                    "detached",
                ]
            )
            with mock.patch.object(
                self.runner, "_run_subprocess", return_value=(0, "")
            ) as run, mock.patch.object(
                self.runner, "_agy_cli_version", return_value="1.3.4"
            ), mock.patch.object(self.runner, "_agy_preflight"), contextlib.redirect_stdout(io.StringIO()):
                code = args.func(args)

        argv = run.call_args.args[0]
        self.assertEqual(code, 0)
        self.assertEqual(args.runtime, "agy")
        self.assertEqual(Path(run.call_args.kwargs["cwd"]).resolve(), root.resolve())
        self.assertEqual(argv[1], "--print=Review.")
        self.assertIn("--json-schema", argv)

    def test_arch_policy_file_threads_agy_catalog_and_same_as(self):
        resolver = sys.modules[self.runner.resolve_role_execution_policy.__module__]
        with tempfile.TemporaryDirectory() as td:
            policy_path = Path(td) / "policy.json"

            def load(roles, agy_models):
                policy_path.write_text(
                    json.dumps({"roles": roles, "agy_models": agy_models}),
                    encoding="utf-8",
                )
                with mock.patch.object(
                    resolver,
                    "discover_agy_models",
                    side_effect=AssertionError("policy catalog was not threaded"),
                ):
                    return self.runner._policy_from_file(policy_path)

            roles = {
                "epic_planner": "carbon",
                "implementation_worker": "helium high",
                "critic": "same as epic_planner",
            }
            policy = load(roles, ["gemini-helium", "gemini-4-carbon"])
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit):
                load(roles, ["gemini-helium"])

        planner = policy["roles"]["epic_planner"]
        self.assertEqual(
            (planner["runtime"], planner["model"], planner["effort"]),
            ("agy", "gemini-4-carbon", "high"),
        )
        self.assertEqual(planner["effort_source"], "preference_default")
        self.assertEqual(
            policy["roles"]["implementation_worker"]["model"],
            "gemini-helium",
        )
        self.assertEqual(policy["roles"]["critic"]["source"], "same_as:epic_planner")
        self.assertEqual(policy["roles"]["critic"]["model"], "gemini-4-carbon")
        self.assertIn("Google AI Ultra", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
