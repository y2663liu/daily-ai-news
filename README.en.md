# Daily AI News

[简体中文](README.md) · **English**

Follow AI model releases, chips, funding, regulation, and enterprise adoption in a daily roundup of up to five stories. The script ranks headlines from Google News RSS and links back to each source. You can get a headline index without an API key or use OpenAI to generate a Chinese analysis.

[Quick start](#quick-start) · [Configure the digest](#configure-the-digest) · [Google Docs export](docs/google-drive.en.md) · [Scheduling](#scheduling) · [Troubleshooting](#troubleshooting)

## Choose a mode

| Goal | How to run | What you need |
| --- | --- | --- |
| Preview the headlines | Add `--preview` | Internet access to the news feeds. No API key required. |
| Save a ranked index | Leave `OPENAI_API_KEY` empty and run without flags | News feeds only, unless you enable Google Docs export. |
| Generate a Chinese digest on your computer | Set `OPENAI_API_KEY` and add `--local-only` | News feeds and OpenAI API access. |
| Save a copy in Google Docs | Set `SAVE_TO_GOOGLE=true` and run without flags | News feeds and Google OAuth. Analysis also requires OpenAI API access. |

Reports stay on your computer by default. **`--local-only` skips the Google upload but can still incur OpenAI charges.** Use `--preview` to skip both services.

## Quick start

You'll need Python 3.10 or later and an internet connection. Use Git to clone the repository, or download and extract the ZIP, open a terminal in the extracted folder, and start with the setup command.

### Windows PowerShell

```powershell
git clone https://github.com/y2663liu/daily-ai-news.git
cd daily-ai-news
.\setup_windows.ps1
.\run_once.ps1 --preview
```

<details>
<summary>If PowerShell blocks scripts</summary>

Run Python directly in the project directory. This leaves your system's execution policy unchanged.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe daily_ai_news.py --preview
```

</details>

### macOS and Linux

```bash
git clone https://github.com/y2663liu/daily-ai-news.git
cd daily-ai-news
bash setup.sh
bash run_once.sh --preview
```

Open `output/每日AI要闻_YYYY-MM-DD_预览.md`. The preview lists up to five headlines, each with its publication time in UTC, publisher, and link. The filename uses your computer's local date.

The default feed is the US English edition of Google News. Previews keep the original headline language. The full digest is written in Chinese. The language links above switch the documentation only.

## Configure the digest

The setup script copies [`.env.example`](.env.example) to `.env` if the file doesn't already exist. For analysis, add your [OpenAI API key](https://platform.openai.com/api-keys) to `.env` and choose a model available to your account. Keep the example file free of real keys.

```dotenv
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
SAVE_TO_GOOGLE=false
```

Run `.\run_once.ps1` on Windows or `bash run_once.sh` on macOS and Linux without `--preview`. The full digest appears in `output/每日AI要闻_YYYY-MM-DD.md`. Running the same report type again on the same day replaces the local file.

If the key is missing, the model call fails, or the response fails validation, the script saves a separate file ending in `_索引.md`. This preserves any full digest you generated earlier. If Google Docs export is enabled, the script also uploads the index.

### Sample story

This fictional excerpt is translated into English. The full report also includes publication times, publishers, article links, and a look at emerging trends.

> **Chip vendor opens testing for on-device models**
>
> - **What happened** — Developers can now test offline inference on two families of mobile chips.
> - **Industry impact** — App teams can measure response times and battery use when a device is offline.
> - **Open question** — How well do the devices perform under sustained use? Independent results are still pending.

### Customize your sources

Add comma-separated search terms to `.env`. The script runs them alongside the [built-in queries](daily_ai_news.py).

```dotenv
EXTRA_QUERIES=on-device inference,AI datacenter power,robotics funding
```

### Settings

| Variable | Default | Effect |
| --- | --- | --- |
| `NEWS_LOOKBACK_HOURS` / `FALLBACK_LOOKBACK_HOURS` | 24 / 48 | Expand the search window if fewer than 8 recent stories qualify. The maximum window is 48 hours. |
| `MAX_ARTICLES_TO_ANALYZE` | 25 | Limit the number of stories sent to the model. A lower limit reduces input size. |
| `GOOGLE_NEWS_HL` / `GOOGLE_NEWS_GL` / `GOOGLE_NEWS_CEID` | `en-US` / `US` / `US:en` | Select the Google News language, region, and edition. |
| `OPENAI_API_MODE` | `responses` | Set to `chat` to use Chat Completions. |
| `OPENAI_MAX_OUTPUT_TOKENS` | 7000 | Cap the model's output. A low limit can cut the report short. |
| `DOC_TITLE_PREFIX` | 每日AI要闻 | Set the prefix for filenames and Google Docs titles. |
| `DRIVE_FOLDER_NAME` | AI Daily News | Choose the destination folder for [Google Docs export](docs/google-drive.en.md). |

## Scheduling

Run a full digest manually first. Check the output and complete Google authorization if you plan to upload reports. Choose one scheduler to avoid duplicate reports and charges.

- **Windows Task Scheduler** — Run `.\install_windows_task.ps1 -RunAt "08:00"` to create `Daily AI News Report`. Remove it with `.\uninstall_windows_task.ps1`. If you set a custom name with `-TaskName`, use the same name when uninstalling. The installer won't overwrite an existing task.
- **Foreground scheduler** — Set `RUN_AT=08:00` in `.env`. Run `.\.venv\Scripts\python.exe local_scheduler.py` on Windows or `.venv/bin/python local_scheduler.py` on macOS and Linux. Leave the terminal open and press Ctrl+C to stop. Only this scheduler reads `RUN_AT`, in local time.
- **cron** — Replace the placeholder path in [cron.example](cron.example) with the absolute path to the project. Add the resulting line to your crontab with `crontab -e`.

## Sources and privacy

The script filters stories by publication time, removes duplicate headlines, and ranks the remaining articles by publisher, keywords, and recency. For analysis, it sends OpenAI the report instructions and each candidate's ID, headline, publisher, timestamp, and RSS summary. The model selects source IDs. The script checks the section structure, story count, and IDs, then fills in the original links, publishers, and timestamps locally.

**Check important claims against the original articles.** RSS summaries can omit context, and the model can select the wrong source.

- Google News receives your search queries. Use public sources and keep private information and access tokens out of queries, titles, and feed URLs.
- Google Docs export sends the report title and body to your Drive. The app requests only `drive.file`. Check who can access the destination folder before uploading.
- Git ignores `.env`, `credentials.json`, `.google-token.json`, `config.json`, `logs/`, and `output/`. Check `git status` before committing. Remove secrets and private links from issue reports and screenshots.

## Troubleshooting

**Why is the preview empty?** Check `logs/run.log`, your internet connection, and the system clock. Verify that the feeds include valid publication dates. The script skips individual feeds that fail and avoids creating a blank report if no stories qualify.

**Why didn't I get a full digest?** If you only see a file ending in `_索引.md`, check that `OPENAI_API_KEY` is set in `.env`. Check model access, API credit, the output limit, and any validation errors in the log. System environment variables take precedence over `.env`.

**Why is there no document in Drive?** Export is off by default. Follow the [Google authorization guide](docs/google-drive.en.md), set `SAVE_TO_GOOGLE=true`, and run without `--preview` or `--local-only`. If the upload fails, the local file remains available.

## Development and testing

Activate the virtual environment and run `python -m unittest discover -s tests -v`. The tests simulate RSS, OpenAI, and Google services and require no credentials. Running `test_google_auth.py` separately **creates a real document in Google Drive**.

Issues and pull requests are welcome. Include steps to reproduce the problem, your Python version, and error messages with sensitive details removed. Add offline tests when you change story selection or report generation.

The code is available under the [MIT License](LICENSE). Article text and third-party material belong to their respective rights holders.

Related project · [Daily Global News](https://github.com/y2663liu/daily-global-news/blob/main/README.en.md)
