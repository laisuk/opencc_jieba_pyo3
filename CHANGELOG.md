# Changelog

All notable changes to this project will be documented in this file.

This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) and uses
the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format.

---

## [0.9.1 - Unreleased]

### Added

- CLI: added `segment --show-offsets` for cut and search modes, emitting
  JSON-escaped token text and zero-based, end-exclusive Unicode scalar and
  UTF-8 byte offsets as TSV in native order after input preprocessing.

- Added `OpenCC.tokenize(text, mode="default", hmm=True)` returning immutable `Token` offsets
  in Unicode scalars and UTF-8 bytes, with Default and Search modes.

- Added `OpenCC.add_word_extended(word, freq=None, tag=None)` to register a Jieba word and its
  Simplified or Traditional counterpart on the same instance.
- CLI: added CJK text encoding auto-detect for subcommand convert input file.

### Changed

- Updated `opencc-jieba-rs` to v0.9.2.

---

## [0.9.0] - 2026-11-18

### Added

- Added `OpenCC.detofu(text, level)` for built-in CJK Extension fallback replacement and
  `OpenCC.detofu_with_custom_file(text, level, path)` for custom UTF-8 mappings that override built-in entries.
  Levels range from `ExtB` through `ExtI`; `all` aliases `ExtB`, and level matching is case-insensitive.
- Added `OpenCC.add_word(word, freq=None, tag=None)` to add or update a single Jieba word, with automatic frequency
  selection when `freq` is omitted and an optional POS tag.
- Added `--detofu [level]` and `--detofu-file <file>` to `convert` and `office`.
- Added compatibility normalization (`-n` / `-E`) to `office`, sharing the
  `Normalize -> Convert -> DeTofu` pipeline with text conversion.
- Added `office -F` / `--convert-filename` to convert the input filename stem when generating a default output path.
- Added CLI regression tests for text and binary streams, encodings, segmentation modes, empty separators,
  input/output aliases, normalization and fallback combinations, and Office conversion.

### Changed

- Updated the native core to the `opencc-jieba-rs` v0.9.0 API.
- Segmentation now uses the Python API's shared formatter. `/` and identical token/POS separators are accepted
  as supplied; CLI help explains the modes, delimiter behavior, and HMM options.
- Kept `segment` focused on Jieba analysis with optional normalization and `-U` dictionaries. Legacy `-D` arguments
  remain accepted but are ignored; `OpenCC` conversion, punctuation conversion, and DeTofu are not applied.
- Split CLI parser construction into `build_parser()` and allowed `main(argv)` for embedded callers and tests.
- Resolved normalization, conversion, and fallback methods once when constructing the shared text pipeline,
  with separate fallback signatures and explicit optional-value narrowing for static type checking.
- Made `office --input` required during argument parsing and constrained `--format` to supported input package formats.
  The format still defaults to the input extension; this option does not convert between document formats.
- Standardized the default Office output name as `<input-stem>_converted.<format>`. Missing extensions on explicit
  output paths are appended automatically; explicit output filename stems are not converted.
- Decoupled Office container processing from `OpenCC` through an `office_text_converter` callable, replacing the
  helper's former `converter` and `punctuation` arguments.
- Expanded Python wrapper and type-stub docstrings to explain configuration handling, dictionary layers,
  segmentation modes, keyword ranking and POS filtering, normalization, and return values.
- Updated GitHub Actions dependencies for wheel and source-distribution builds.

### Fixed

- Preserved explicitly empty `segment --delim` and `--separator` values instead of replacing them with defaults.
- Read stdin without closing its file descriptor and supported already-decoded text streams for embedded CLI use.
- Rejected input/output aliases, including existing symbolic links and hard links, before CLI output can overwrite
  input.
- Built Office/EPUB output in a temporary archive beside the destination, validated ZIP integrity, and replaced the
  destination only after successful completion, preserving existing output if conversion or validation fails.
- Narrowed PPTX text-part selection to slides, notes, masters, layouts, comments, and comment authors using package
  paths rather than broad filename matching. Preserved XLSX shared/inline-string targeting, optional font preservation,
  and EPUB `mimetype` ordering and storage rules.
- Corrected the search-mode docstring example to use the default space delimiter.

### Performance

- Optimized font placeholder restoration during Office and EPUB document conversion.
- Replaced repeated whole-document string replacements with a single-pass restoration algorithm, avoiding quadratic
  performance degradation when processing documents containing numerous font declarations.
- Reduced unnecessary string allocations and repeated scans of XML/XHTML content.
- Preserved existing font declarations, placeholder formats, conversion behavior, and public APIs.
- Improved performance for font-heavy documents, particularly large EPUB files with thousands of font declarations.

### Tests

- Added regression coverage for font placeholder restoration, including known and unknown placeholders and non-recursive
  replacement behavior.

### Removed

- Removed the `office --auto-ext` flag; extension completion is now automatic. Existing scripts should omit the flag.

---

## [0.8.0] - 2026-08-26

### Added

- Added post-load custom `OpenCC` conversion dictionaries with `CustomDictSpec` and `CustomDictFileSpec`, supporting
  per-slot `append` and `override` modes.
- Added `OpenCC.load_custom_dicts()` and `OpenCC.load_custom_dict_files()` for applying in-memory mappings and plaintext
  dictionary files to the current converter instance.
- Added `OpenCC.available_slots()` to expose canonical custom-dictionary slot names from the Rust core.
- Added `OpenCC.from_dicts()` and `OpenCC.from_dict_files()` convenience constructors for instances initialized with
  custom `OpenCC` conversion dictionaries.
- Added structured Jieba user-dictionary entries with `UserDictEntry`, requiring `word` and `freq` with an optional POS
  `tag`.
- Added `OpenCC.load_user_dict_entries()` and `OpenCC.load_user_dict_files()` for post-loading Jieba user dictionaries
  onto the current converter instance.
- Added `OpenCC.from_user_dict_entries()` and `OpenCC.from_user_dict_files()` convenience constructors for instances
  initialized with Jieba user dictionaries.
- Added Python type definitions for custom `OpenCC` dictionaries and Jieba user-dictionary entries.
- Added Unicode compatibility normalization APIs:
    - `OpenCC.normalize_compat()` for CJK compatibility ideograph normalization.
    - `OpenCC.normalize_unicode_compat()` for extended Unicode compatibility and variant normalization.
    - `OpenCC.normalize_compat_extended()` for combined extended Unicode and CJK compatibility normalization.
- Added CLI `-n` / `--norm-compat` to normalize CJK compatibility ideographs before conversion.
- Added CLI `-E` / `--norm-compat-extended` to apply extended Unicode compatibility normalization before conversion;
  this takes precedence over `--norm-compat`.
- Added CLI `-D` / `--custom-dict <slot:mode:path>` for loading custom `OpenCC` dictionary files. The option may be
  repeated and supports Windows drive-letter paths.
- Added CLI `-U` / `--user-dict-file <file>` for loading Jieba user-dictionary files. The option may be repeated.
- Added custom `OpenCC` and Jieba user-dictionary support to the `convert` and `office` CLI subcommands, with Jieba
  user-dictionary support for `segment`.
- Added Python integration tests covering conversion, Jieba segmentation and tagging, keyword extraction, custom
  dictionaries, user dictionaries, config switching, Unicode compatibility normalization, and combined Jieba + `OpenCC`
  custom phrase conversion.

### Changed

- Updated `opencc-jieba-rs` from v0.7.6 to the v0.8.0 core API.
- Custom `OpenCC` dictionaries and Jieba user dictionaries now use the Rust core's post-load model, allowing both
  dictionary layers to compose on the same `OpenCC` instance.
- CLI converter initialization now loads Jieba user dictionaries before custom `OpenCC` dictionaries so phrase mappings
  can use the customized Jieba segmentation.
- Refactored shared CLI dictionary option parsing and converter construction across `convert`, `segment`, and `office`.
- Updated Python type stubs to expose custom dictionary, user dictionary, available-slot, and Unicode compatibility
  normalization APIs.

---

## [0.7.5] - 2026-05-08

### Changed

- Added `separator` argument in `jieba_segment_join()` for segment method `"tag"`.
- Changed `jieba_segment_join()` default `delim` from `"/"` to `" "` to avoid readability conflicts with the default POS
  `separator="/"`.
- Updated Python type stubs to match runtime defaults and expose `config`, `set_config()`, and `jieba_segment_join()`.
- Updated `requires-python` metadata to `>=3.8` to match the `abi3-py38` build target.
- Included `py.typed` in release packaging.
- Updated `opencc-jieba-rs` to v0.7.6.
- CLI: optimized subcommand `segment`.

### Fixed

- Fixed `segment --mode tag --no-hmm` so the CLI passes the HMM flag to `jieba_tag()`.
- Updated sample scripts to use the public `opencc_jieba_pyo3` import path and current `jieba_segment_join()` API.
- Removed tracked platform-specific native extension artifacts from the duplicate `python/` package tree.

---

## [0.7.4] - 2026-04-10

### Added

- Added `tag` mode in CLI subcommand `segment`.
- Added `jieba_segment_join()`

### Changed

- Update opencc-jieba-rs to v0.7.4
- Optimized office_helper for handling `XLSX`

### Fixed

- Fix CLI config handling to support case-insensitive `OpenCC` configs

---

## [0.7.3] - 2026-03-17

### Changed

- Update opencc-jieba-rs to v0.7.3

---

## [0.7.2] - 2025-11.07

### Changed

- Update opencc-jieba-rs to v0.7.2

---

## [0.7.1] - 2025-10-08

### Changed

- Update opencc-jieba-rs to v0.7.1

---

## [0.7.0] - 2025-08-22

### Changed

- Update opencc-jieba-rs to v0.7.0

---

## [0.6.0] 2025-07-12

### Added

- Add Office and Epub documents support in Chinese text conversion.

### Changed

- Update opencc-jieba-rs to v0.6.0

---

## [0.5.3] - 2025-06-27

### Changed

- Update opencc-jieba-rs to v0.5.3

---

## [0.5.2] – 2025-06-19

### Added

- Add set_config (), get_config () and supported_configs ()
- Add opencc_jieba_py03 executable script

### Changed

- Code optimized

### Fixed

- Fixed type runtimes warnings in Python 3.8

---

## [0.5.1] – 2025-06-13

### Added

- **Segment command**: CLI support for Chinese word segmentation using Jieba.
- **Customizable delimiters**: `--delim` (`-d`) option added to `segment` subcommand for setting output separator (e.g.,
  space, slash, etc.).
- Python API: `.segment(text: str, delim: str = " ")` method added to `OpenCC` class.

### Changed

- Improved CLI argument parsing, help message formatting, and file encoding handling.

---

## [0.5.0] – 2025-06-12

### Added

- Initial release of `opencc-jieba-pyo3` on PyPI.
- Python bindings for Rust-powered `OpenCC` conversion and Jieba segmentation using PyO3.
- Support for standard `OpenCC` conversion configs:
    - `s2t`, `s2tw`, `s2twp`, `s2hk`, `t2s`, `tw2s`, `tw2sp`, `hk2s`, `jp2t`, `t2jp`
- CLI tool: `python -m opencc_jieba_rs` with options for text conversion.
- Binary wheels for Linux, macOS, and Windows via `maturin`.
- UTF-8 encoding handling with fallback for BOM detection.

---
