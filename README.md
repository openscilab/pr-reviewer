<div align="center">
    <h1>PR-Reviewer: AI-powered GitHub Pull Request Reviewer</h1>
    <br/>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/built%20with-Python3-green.svg" alt="built with Python3"></a>
    <a href="https://github.com/openscilab/pr-reviewer"><img alt="GitHub repo size" src="https://img.shields.io/github/repo-size/openscilab/pr-reviewer"></a>
</div>

----------


## Overview
<p align="justify">
PR-Reviewer is an AI-powered GitHub Action that automatically reviews pull requests using large language models (LLMs). It analyzes pull request descriptions and code changes, identifies potential issues, and posts review results directly to GitHub.
It supports Gemini, OpenAI, Anthropic, and OpenRouter, with customizable review prompts and configuration options.
</p>
<table>
    <tr>
        <td align="center">Github Stars</td>
        <td align="center">
            <a href="https://github.com/openscilab/pr-reviewer">
                <img src="https://img.shields.io/github/stars/openscilab/pr-reviewer.svg?style=social&label=Stars">
            </a>
        </td>
    </tr>
</table>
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


## Installation

PR-Reviewer is available as a GitHub Action. Add the following workflow to `.github/workflows/pr-reviewer.yml`:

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
      - name: PR Reviewer
        uses: openscilab/pr-reviewer@v0.1
        with:
          bot_github_token: ${{ secrets.BOT_GITHUB_TOKEN }}
          ai_api_key: ${{ secrets.AI_API_KEY }}
```

## Usage
TODO

## Issues & bug reports

Just fill an issue and describe it. We'll check it ASAP! or send an email to [pr-reviewer@openscilab.com](mailto:pr-reviewer@openscilab.com "pr-reviewer@openscilab.com"). 

- Please complete the issue template

## Show your support


### Star this repo

Give a ⭐️ if this project helped you!

### Donate to our project
If you do like our project and we hope that you do, can you please support us? Our project is not and is never going to be working for profit. We need the money just so we can continue doing what we do ;-) .			

<a href="https://openscilab.com/#donation" target="_blank"><img src="https://github.com/openscilab/pr-reviewer/raw/main/otherfiles/donation.png" height="90px" width="270px" alt="PR-Reviewer Donation"></a>