# Equipment Manager 🗂️

社内備品の貸出・返却を管理するオープンソースAPIです。  
FastAPI + SQLiteで動作し、ChatGPT Actionsからも操作できます。

## 機能

- 備品の登録・一覧・状態確認
- 貸出登録・返却処理
- 貸出中一覧・履歴取得
- 在庫超過の貸出を自動拒否

## クイックスタート

### Docker（推奨）

```bash
git clone https://github.com/your-username/equipment-manager
cd equipment-manager
docker compose up -d
```

API: http://localhost:8000  
Swagger UI: http://localhost:8000/docs

### ローカル実行

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
```

## GPT Actionsとして使う

1. サーバーをデプロイ（自社サーバーまたはVPS）
2. ChatGPTのGPT Editorで「Actions」を追加
3. `openapi.yaml` の内容を貼り付け
4. サーバーURLを変更して保存

これで「MacBookを借りたい」「今誰が何を借りてる？」などをGPTに話しかけるだけで操作できます。

## APIエンドポイント

| Method | Path | 説明 |
|--------|------|------|
| GET | /items | 備品一覧 |
| POST | /items | 備品登録 |
| GET | /items/{id}/status | 在庫状態確認 |
| POST | /loans | 貸出登録 |
| PATCH | /loans/{id}/return | 返却 |
| GET | /loans/active | 貸出中一覧 |
| GET | /loans/history | 貸出履歴 |

## テスト実行

```bash
pip install pytest httpx
pytest tests/
```

## ライセンス

MIT License

## 作者

Shinohara Realty LLC / Kenji Shinohara
