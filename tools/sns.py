from google import genai


def generate_sns_post(client: genai.Client, platform: str, topic: str, tone: str, goal: str, hashtags: bool) -> str:
    platform_rules = {
        "X (Twitter)": "140文字以内（日本語）。簡潔でインパクトのある文章。",
        "Instagram": "絵文字を適度に使用。改行を多用して読みやすく。キャプション形式。",
        "Facebook": "少し長めでも可。丁寧で共感を呼ぶ文章。",
        "LinkedIn": "プロフェッショナルな文体。ビジネス価値を強調。",
        "Threads": "会話的で親しみやすい文章。140文字程度。",
    }

    rule = platform_rules.get(platform, "適切な長さと形式で。")
    hashtag_instruction = "末尾に関連するハッシュタグを5つ追加する。" if hashtags else "ハッシュタグは不要。"

    prompt = f"""あなたはSNSマーケターのプロです。以下の条件で{platform}の投稿文を作成してください。

## 条件
- プラットフォーム: {platform}
- 投稿のテーマ: {topic}
- 文体・トーン: {tone}
- 投稿の目的: {goal}

## プラットフォームのルール
{rule}

## ハッシュタグ
{hashtag_instruction}

投稿文を3パターン作成してください:"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text
