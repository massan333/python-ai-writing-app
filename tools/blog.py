from google import genai


def generate_blog_article(client: genai.Client, topic: str, tone: str, target: str, length: str, keywords: str) -> str:
    length_map = {"短め (800字)": "800字程度", "普通 (1500字)": "1500字程度", "長め (3000字)": "3000字程度"}
    word_count = length_map.get(length, "1500字程度")
    keywords_instruction = f"\n- キーワードを自然に含める: {keywords}" if keywords.strip() else ""

    prompt = f"""あなたはプロのブログライターです。以下の条件でブログ記事を書いてください。

## 条件
- テーマ: {topic}
- 文体・トーン: {tone}
- 想定読者: {target}
- 文字数: {word_count}{keywords_instruction}

## 出力形式
以下の構成でMarkdown形式で書いてください:
1. 魅力的なタイトル (# タイトル)
2. 導入文 (読者の興味を引く)
3. 本文 (見出しを使って読みやすく構成)
4. まとめ

記事を書いてください:"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text


def generate_blog_outline(client: genai.Client, topic: str, target: str) -> str:
    prompt = f"""ブログ記事のアウトラインを作成してください。

- テーマ: {topic}
- 想定読者: {target}

以下の形式でアウトラインを出力してください:
- タイトル案を3つ
- 記事構成（見出しと各セクションの概要）"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text
