name: Daily Notify

on:
  schedule:
    # 每天 UTC 23:30 = 台灣時間每天早上 07:30 自動執行
    - cron: "30 23 * * *"
  workflow_dispatch:

jobs:
  run-script:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install requests beautifulsoup4
      - run: python notify.py
