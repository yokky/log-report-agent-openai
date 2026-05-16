# Log Report Agent (OpenAI)

OpenAI GPT Function Calling を使ったログ解析・レポート生成エージェント。

## 概要
アプリケーションログ・アクセスログを解析し、デイリー/ウィークリーの Markdown レポートを自動生成する。
LLM エージェントが 10 個のツール関数を自律的に呼び出し、分析結果をレポートにまとめる。

## 技術スタック
- Python 3.11
- OpenAI API (GPT-5.4) - Function Calling + Streaming
- LangChain 不使用 (素の openai SDK のみ)

## プロジェクト構成
```
main.py              - CLI エントリーポイント (daily/weekly/generate-samples)
agent.py             - エージェント (OpenAI Function Calling ループ + ストリーミング)
config.py            - 設定 (モデルID、パス)
data_generator.py    - サンプルログ生成 (7日分、エラースパイクパターン含む)
tools/
  __init__.py        - ツール関数登録 + OpenAI Function Calling スキーマ定義
  log_parser.py      - ログ読み込み (load_app_logs, load_access_logs, load_logs_for_date_range)
  error_analyzer.py  - エラー分析 (analyze_error_frequency, get_error_details)
  performance_analyzer.py - パフォーマンス分析 (analyze_response_times, analyze_status_codes)
  traffic_analyzer.py     - トラフィック分析 (analyze_traffic_volume, compare_traffic_across_days)
  report_writer.py   - レポート保存 (save_report)
prompts/
  templates.py       - システムプロンプト、デイリー/ウィークリーのプロンプトテンプレート
data/sample_logs/    - サンプルログ (JSON Lines形式)
output/              - 生成レポート出力先
```

## セットアップ
```bash
pip install -r requirements.txt
```

`.env` ファイルに OpenAI API キーを設定:
```
OPENAI_API_KEY=sk-...
```

## コマンド
```bash
python main.py generate-samples              # サンプルログ生成
python main.py daily --date 2026-05-11       # デイリーレポート
python main.py weekly --start 2026-05-08 --end 2026-05-14  # ウィークリーレポート
```

## ログ形式
- JSON Lines (1行1エントリ)
- app.log: `{timestamp, level, service, message, error?, trace_id?}`
- access.log: `{timestamp, method, path, status, response_time_ms, ip, user_agent}`

## 設計方針
- ツール関数内で数値計算 (p50/p95/p99等) を実行し、LLM は解釈と文章作成に集中
- エージェントが OpenAI Function Calling でツール呼び出し順序を自律的に判断
- ストリーミングでトークン単位のリアルタイム表示
- 最大 20 イテレーションで自動停止 (無限ループ防止)
- サンプルデータの 2026-05-11 に payment-service の TimeoutError スパイクを仕込み済み
