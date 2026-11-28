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

The GitHub University currently publishes three reproducible Module 1 RC studies:

1. `studies/m1_rc_transient_r012`
2. `studies/m1_rc_methods_r013`
3. `studies/m1_rc_sinusoidal_r014`

At the time of this check, those three studies were not present in the Hugging Face University file listing. The Hugging Face snapshot contained the earlier public studies on memory/fields, Guard Angel and the electricity-memory bridge, together with the curriculum and X9 report.

The GitHub Vatican Library already catalogued R012–R014 in `catalog.json`. This pass added granular source-scope files:

- `catalogs/m1_rc_transient_sources_r012.json`
- `catalogs/m1_rc_methods_sources_r013.json`
- `catalogs/m1_rc_sinusoidal_sources_r014.json`
- `catalogs/README.md`

At the time of this check, those granular RC catalogs were not present in the Hugging Face Library snapshot.

## Status

No Hugging Face repository file was modified in this pass. The authenticated inspection succeeded, but no successful write path was completed. Therefore the Hugging Face datasets should continue to be described as dated manual snapshots, not as current mirrors.

## Proposed next synchronization

A bounded next snapshot can copy only public project-authored material:

- the three study `README.md` files;
- their `manifest.json` and `sources.json` files;
- an updated dataset `README.md` and `snapshot.json`;
- the three granular source catalogs and catalog index for the Library.

Generated CSV, JSON, SVG and Python artifacts may be added in a later pass after checking file-size, presentation and reuse expectations. Third-party source documents should remain references only.

This record reports repository state and completed publication actions. It does not assert learner mastery, physical validation or automatic synchronization across platforms.
