# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](http://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Added
- Configurable HTTP request timeout for AI providers through the `timeout` option
- Configurable retry count for AI provider HTTP requests through the `max_retries` option
- Reaction to comments from unauthorized users attempting to trigger reviews
- Reaction to comments when a review fails due to an error
- Reaction to comments after a successful review
- Support for removing comment reactions
- Cerebras provider
- NVIDIA provider
### Changed
- Test system modified
- Validation system modified
- `README.md` updated
- AI provider calls refactored into separate functions
- Comment reaction handling centralized in `GitHubClient` class
- Provider dispatch in `call_llm` function simplified
- `run` function modified
- Default `max_tokens` increased to 16384
## [0.1] - 2026-12-15
### Added
- Gemini provider
- OpenAI provider
- Anthropic provider
- Openrouter provider


[Unreleased]: https://github.com/openscilab/pr-reviewer/compare/v0.1...dev
[0.1]: https://github.com/openscilab/pr-reviewer/compare/2983252...v0.1
