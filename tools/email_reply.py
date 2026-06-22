from google import genai


def generate_email_reply(client: genai.Client, original_email: str, intent: str, tone: str, points: str) -> str:
    points_instruction = f"\n- 必ず触れるポイント: {points}" if points.strip() else ""

    prompt = f"""あなたはビジネスメールの専門家です。以下の受信メールへの返信を作成してください。

## 受信メール
{original_email}

## 返信の条件
- 返信の意図: {intent}
- 文体・トーン: {tone}{points_instruction}

## 注意事項
- 自然で読みやすい日本語で書く
- 適切な敬語を使用する
- 件名も含めて出力する

返信メールを書いてください:"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text


def generate_email_from_scratch(client: genai.Client, purpose: str, recipient: str, tone: str, points: str) -> str:
    prompt = f"""以下の条件でメールを作成してください。

## 条件
- メールの目的: {purpose}
- 送り先: {recipient}
- 文体・トーン: {tone}
- 伝えたいこと: {points}

件名と本文を含む完成したメールを書いてください:"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text
