# Equipment Manager — SKILL.md

## このスキルの目的

`equipment-manager` プロジェクトのコーディング・拡張・デバッグを Claude が正確に支援するためのガイド。
このファイルを読んだ Claude は、プロジェクトの構造・設計方針・制約を把握した状態で作業できる。

---

## プロジェクト概要

| 項目 | 内容 |
|------|------|
| 用途 | 社内備品の貸出・返却管理 |
| 公開形態 | GitHub OSS（MIT） |
| 対応AI | ChatGPT Actions（openapi.yaml）、Claude（mcp_server.py） |
| ターゲット | 〜50人規模の中小企業 |

---

## ファイル構成

```
equipment-manager/
├── api/
│   ├── main.py              # FastAPI アプリ本体・ルーター登録
│   └── routers/
│       ├── items.py         # 備品CRUD
│       └── loans.py         # 貸出・返却・履歴
├── models/
│   └── database.py          # SQLite 接続・テーブル初期化
├── data/
│   └── equipment.db         # SQLite DB（.gitignore対象）
├── tests/
│   └── test_api.py          # pytest（TestClient使用）
├── mcp_server.py            # Claude用 MCPサーバー
├── openapi.yaml             # GPT Actions登録用
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── SKILL.md                 # このファイル
└── README.md
```

---

## データモデル

### items テーブル

| カラム | 型 | 説明 |
|--------|----|------|
| id | INTEGER PK | 自動採番 |
| name | TEXT | 備品名（必須） |
| description | TEXT | 説明（任意） |
| category | TEXT | カテゴリ（例：PC、プロジェクター） |
| quantity | INTEGER | 総数（デフォルト1） |
| created_at | TIMESTAMP | 登録日時 |

### loans テーブル

| カラム | 型 | 説明 |
|--------|----|------|
| id | INTEGER PK | 自動採番 |
| item_id | INTEGER FK | items.id |
| borrower_name | TEXT | 借りた人の名前（必須） |
| borrower_email | TEXT | メール（任意） |
| quantity | INTEGER | 借りた数 |
| loaned_at | TIMESTAMP | 貸出日時 |
| due_date | DATE | 返却期限（任意、YYYY-MM-DD） |
| returned_at | TIMESTAMP | 返却日時（NULLなら貸出中） |
| note | TEXT | メモ（任意） |

---

## 設計方針（変えてはいけないこと）

1. **依存を最小化** — SQLite のみ。PostgreSQL等への移行は不要。
2. **認証なし** — 社内LAN前提。認証が必要な場合は別途ミドルウェアで対応。
3. **ファイル完全置換** — 部分編集より全ファイル書き直しを優先（オーナーの好み）。
4. **テスト必須** — 新機能追加時は `tests/test_api.py` にテストを追加すること。
5. **8ファイル原則** — LocalRAG-Pro と同じ思想。ファイルを増やしすぎない。

---

## MCPサーバーの使い方（Claude Desktop）

`claude_desktop_config.json` に以下を追加：

```json
{
  "mcpServers": {
    "equipment-manager": {
      "command": "python",
      "args": ["/path/to/equipment-manager/mcp_server.py"],
      "env": {}
    }
  }
}
```

**前提：** equipment-manager API が `http://localhost:8000` で起動していること。

---

## GPT Actionsの登録手順

1. ChatGPT の「GPT を作成」→「アクション」→「新しいアクションを追加」
2. `openapi.yaml` の内容を貼り付け
3. `servers.url` を実際のサーバーURLに変更（例：`https://equipment.example.com`）
4. 保存して動作確認

---

## よくある拡張リクエストと対応方針

| リクエスト | 対応ファイル | 注意点 |
|-----------|-------------|--------|
| 返却期限超過アラート | loans.py に GET /loans/overdue を追加 | due_date < today AND returned_at IS NULL |
| カテゴリ別フィルタ | items.py の list_items にクエリパラメータ追加 | ?category=PC |
| CSV エクスポート | routers/ に export.py を追加 | StreamingResponse使用 |
| Slack通知 | loans.py の return_item / create_loan 内でhttpx.post | 環境変数 SLACK_WEBHOOK_URL |
| 認証追加 | main.py に API Key ミドルウェア追加 | LocalRAG-Pro の方式を参考に |

---

## テスト実行

```bash
cd equipment-manager
pytest tests/ -v
```

テスト用DBは `tempfile.mktemp()` で自動生成・分離されるため、本番DBへの影響なし。

---

## 開発時の注意

- Python は system Python（venv不使用）
- PowerShell での実行を想定
- `uvicorn api.main:app --reload` で開発サーバー起動
- Swagger UI: http://localhost:8000/docs
