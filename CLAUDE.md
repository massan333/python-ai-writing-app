# CLAUDE.md

このファイルは、リポジトリ内のコードを扱う Claude Code (claude.ai/code) 向けのガイドです。

## アプリの起動方法

```bash
# 依存パッケージのインストール
pip install -r requirements.txt

# 環境変数の設定
cp .env.example .env
# .env を編集して GEMINI_API_KEY を設定する

# Streamlit アプリの起動
streamlit run app.py
```

## アーキテクチャ

Google Gemini 2.0 Flash を使った日本語ライティング支援の Streamlit アプリ。エントリーポイントは `app.py` で、UI とルーティングをすべて担う。サイドバーで5つのツールを選択すると、対応するページ関数が描画される。

**ツールモジュール**（`tools/` 配下）は各自 1〜2 個の関数を公開している。`genai.Client` とユーザー入力を受け取り、日本語プロンプトを組み立てて `client.models.generate_content(model="gemini-2.0-flash", contents=prompt)` を呼び出し、`response.text` を返す。共通基底クラスはなく、各ツールは独立している。

- `tools/blog.py` — ブログ記事・アウトライン生成
- `tools/email_reply.py` — 返信メール・新規メール作成
- `tools/rewrite.py` — 文章リライト・校正
- `tools/sns.py` — SNS 投稿文生成（X、Instagram、Facebook、LinkedIn、Threads）
- `tools/summary.py` — 文章要約・重要ポイント抽出

**API キーの流れ**: `app.py` の `get_client()` が `st.session_state["api_key"]` を優先し、なければ環境変数 `GEMINI_API_KEY` を参照する。どちらも未設定の場合は `None` を返し、各ページ関数がエラーを表示して API 呼び出しをスキップする。

## 規約

- プロンプトと UI テキストはすべて日本語。
- `genai.Client` は `get_client()` でレンダリングごとに一度だけ生成し、各ページ関数に引数として渡す。ツールモジュール内では生成しない。
- モデルはすべてのツール関数で `"gemini-2.0-flash"` にハードコードされている。
