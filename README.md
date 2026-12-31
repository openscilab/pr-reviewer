<div align="center">
    <h1>PR-Reviewer: AI-powered GitHub Pull Request Reviewer</h1>
    <br/>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/built%20with-Python3-green.svg" alt="built with Python3"></a>
    <a href="https://github.com/openscilab/pr-reviewer"><img alt="GitHub repo size" src="https://img.shields.io/github/repo-size/openscilab/pr-reviewer"></a>
    <a href="https://github.com/openscilab/pr-reviewer"><img src="https://img.shields.io/github/stars/openscilab/pr-reviewer.svg?style=social&label=Stars"></a>
</div>

----------


## Overview
<p align="justify">
PR-Reviewer is an AI-powered GitHub Action that automatically reviews pull requests using large language models (LLMs). It analyzes pull request descriptions and code changes, identifies potential issues, and posts review results directly to GitHub.
It supports Gemini, OpenAI, Anthropic, OpenRouter, Cerebras, and NVIDIA, with customizable review prompts and configuration options.
</p>

<table>
    <tr> 
        <td align="center">Branch</td>
        <td align="center">main</td>
        <td align="center">dev</td>
    </tr>
    <tr>
        <td align="center">CI</td>
        <td align="center">
            <img src="https://github.com/openscilab/pr-reviewer/actions/workflows/test.yml/badge.svg?branch=main">
        </td>
        <td align="center">
            <img src="https://github.com/openscilab/pr-reviewer/actions/workflows/test.yml/badge.svg?branch=dev">
            </td>
    </tr>
</table>
<table>
    <tr> 
        <td align="center">Code Quality</td>
        <td align="center"><a href="https://www.codefactor.io/repository/github/openscilab/pr-reviewer"><img src="https://www.codefactor.io/repository/github/openscilab/pr-reviewer/badge" alt="CodeFactor"></a></td>
        <td align="center"><a href="https://app.codacy.com/gh/openscilab/pr-reviewer/dashboard?utm_source=gh&utm_medium=referral&utm_content=&utm_campaign=Badge_grade"><img src="https://app.codacy.com/project/badge/Grade/6e715063b7f84a4a9f4e19a1d9550799"></a></td>
    </tr>
</table>


## Usage

PR-Reviewer is available as a GitHub Action.

Add the following workflow to `.github/workflows/pr-reviewer.yml`:

```yaml
name: PR Reviewer

on:
  issue_comment:
    types: [created]

permissions:
  contents: read
  pull-requests: write
  issues: write

jobs:
  review:
    if: github.event.issue.pull_request
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4
        with:
          ref: ${{ github.event.repository.default_branch }}
          persist-credentials: false
      
      - name: PR Reviewer
        uses: openscilab/pr-reviewer@v0.1
        with:
          bot_github_token: ${{ secrets.BOT_GITHUB_TOKEN }}
          ai_api_key: ${{ secrets.AI_API_KEY }}
```

> [!NOTE]
> Add `BOT_GITHUB_TOKEN` and `AI_API_KEY` to your repository secrets.

> [!NOTE]
> `BOT_GITHUB_TOKEN` should be a GitHub token with permission to read pull requests and write reviews and comments.

> [!NOTE]
> `AI_API_KEY` should be an API key for your selected AI provider.


Create a `.pr-reviewer` file in your repository root:

```toml
[reviewer]
mention = "@pr-reviewer review"
allowed_users = ["your-github-username"]
max_diff_chars = 60000
ignore_patterns = ["*.lock", "dist/*"]

[ai]
provider = "openrouter"
model = "openrouter/free"
temperature = 0.1
max_tokens = 16384
timeout = 120
max_retries = 3

[prompt]
system = """
You are a senior software engineer reviewing a GitHub pull request.
Focus on bugs, security issues, edge cases, breaking changes, and missing tests.
Be concise, specific, and constructive.
"""
```

Comment on a pull request using the configured mention:

```
@pr-reviewer review
```

You can also provide additional instructions:

```
@pr-reviewer review
Focus on security vulnerabilities and performance issues.
```

PR-Reviewer checks the comment author against `allowed_users`, analyzes the pull request diff, and posts the AI-generated review.

### Configuration options

| Option | Default | Description |
|---|---|---|
| `mention` | `@pr-reviewer review` | Comment command that triggers the review. |
| `allowed_users` | `[]` | GitHub usernames allowed to trigger reviews. |
| `max_diff_chars` | `60000` | Maximum number of diff characters processed. |
| `ignore_patterns` | `[]` | File patterns excluded from the review. |
| `provider` | `gemini` | AI provider. Supported values: `gemini`, `openai`, `anthropic`, `openrouter`, `cerebras`, `nvidia`. |
| `model` | `gemini-2.5-flash` | AI model used for the review. |
| `temperature` | `0.1` | Controls the randomness of AI responses. |
| `max_tokens` | `16384` | Maximum number of tokens generated. |
| `timeout` | `120` | Maximum duration of AI provider HTTP requests in seconds. |
| `max_retries` | `3` | Maximum number of retries for failed AI API requests. |
| `base_url` | `""` | Optional custom API base URL. |
| `system`   | Senior software engineer | Custom system prompt.|


## Security considerations

> [!IMPORTANT]
> Before using PR-Reviewer in your repository, consider the following security recommendations.

- **Restrict authorized users:** Configure `allowed_users` with trusted GitHub usernames only. Users listed in this option can trigger AI reviews.
- **Use least-privilege tokens:** Grant `BOT_GITHUB_TOKEN` only the permissions required to read pull requests and write reviews and comments.
- **Protect repository secrets:** Store `BOT_GITHUB_TOKEN` and `AI_API_KEY` as GitHub Actions secrets. Never expose them in configuration files, prompts, pull request comments, or code.
- **Review AI provider policies:** Pull request descriptions, comments, and code diffs are sent to your configured AI provider. Review its data handling, privacy, and retention policies before sending sensitive information.
- **Be aware of prompt injection:** Pull request content is untrusted input. Although PR-Reviewer includes prompt-injection mitigations, AI-generated reviews are not guaranteed to be immune to manipulation.
- **Verify AI-generated reviews:** Manually inspect AI-generated suggestions before applying changes, approving pull requests, or merging code.
- **Use trusted AI endpoints:** If you configure a custom `base_url`, ensure it belongs to a trusted provider, as repository content and your AI API key may be sent to that endpoint.
- **Limit workflow permissions:** Configure GitHub Actions permissions to grant only the access required by PR-Reviewer.


## Issues & bug reports

Just fill an issue and describe it. We'll check it ASAP! or send an email to [pr-reviewer@openscilab.com](mailto:pr-reviewer@openscilab.com "pr-reviewer@openscilab.com"). 

- Please complete the issue template

## Show your support


### Star this repo

Give a ⭐️ if this project helped you!

### Donate to our project
If you do like our project and we hope that you do, can you please support us? Our project is not and is never going to be working for profit. We need the money just so we can continue doing what we do ;-) .			

<a href="https://openscilab.com/#donation" target="_blank"><img src="https://github.com/openscilab/pr-reviewer/raw/main/otherfiles/donation.png" height="90px" width="270px" alt="PR-Reviewer Donation"></a>