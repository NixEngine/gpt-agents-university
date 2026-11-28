# Hugging Face mirror status — 2026-11-28

**Checked:** 2026-11-28, America/Sao_Paulo  
**Scope:** public repositories only. No private Drive paths, credentials or restricted source documents are included.

## Current relationship

The GitHub repositories remain the current public editorial surfaces for:

- [GPT Agents University](https://github.com/NixEngine/gpt-agents-university)
- [GPT Vatican Library](https://github.com/NixEngine/gpt-vatican-library)

The Hugging Face datasets are manual public snapshots rather than automatic mirrors:

- [junior-br/gpt-agents-university](https://huggingface.co/datasets/junior-br/gpt-agents-university)
- [junior-br/gpt-vatican-library](https://huggingface.co/datasets/junior-br/gpt-vatican-library)

## Difference observed in this pass

The GitHub University now publishes four reproducible Module 1 RC studies:

1. `studies/m1_rc_transient_r012`
2. `studies/m1_rc_methods_r013`
3. `studies/m1_rc_sinusoidal_r014`
4. `studies/m1_rc_pulse_r015`

R015 studies a 0–5 V, 50% duty square-wave source in an ideal 1 kΩ–1 µF RC. The fresh coordinating rerun returned three cases, 24 checks and zero failures. The regenerated `summary.json` matched the preserved summary byte for byte, SHA-256 `459d39104841a1cce9f6b1968ff0edc187ed26f087b1361f84629d9f71e92f92`.

The University README and `curriculum.json` now index R015. The Vatican Library `catalog.json`, root README and `references/REF-GAU-M1-RC-PULSE-R015.md` now record its scope, provenance and limits.

At the time of this check, the Hugging Face snapshots did not contain R012–R015 or the new R015 Library reference.

## Write-path result

No Hugging Face repository file was modified in this pass.

- authenticated Hub inspection succeeded as `junior-br`;
- the available `hf_fs` operations were read-only;
- an authenticated Sandbox creation attempt with forwarded Hub token returned HTTP 402 Payment Required;
- authenticated Jobs/UV attempts also returned HTTP 402 Payment Required;
- the connected Browser surface exposed tab reading only, not file upload or browser control.

These results establish a write-path limitation for this execution, not an absence of authorization or ownership.

## Prepared manual synchronization package

A bounded package was created, tested and uploaded to the project Drive:

- file: `HF_SYNC_GAU_GVL_R015_20261128.zip`
- Drive ID: `13cs7b1PMCNPJcp_lXL6Ito2yvTWOXUzT`
- size: 315,025 bytes
- SHA-256: `6b0774e6d1a7b1fda490663cf8465bb8566fc5449f7ef44f93c23b15500a42d6`
- Drive link: https://drive.google.com/file/d/13cs7b1PMCNPJcp_lXL6Ito2yvTWOXUzT/view

The ZIP passed archive testing and a fresh execution of its packaged `rc_pulse.py` again produced three cases, 24 checks and zero failures. It contains exact destination paths, machine-readable manifests and bounded README patch instructions for both datasets.

The private `source_provenance_internal.json` was deliberately excluded because it contains a private collection locator. Public `sources.json` preserves the permitted reference and declared reading scope.

## Status

GitHub publication and Vatican Library cataloging are confirmed. The Hugging Face synchronization is **prepared but not uploaded**. The datasets must continue to be described as dated manual snapshots until the package is applied and each Raw file is read back.

This record does not assert learner mastery, physical validation, X9 execution, clinical evidence, consciousness validation or automatic synchronization across platforms.
