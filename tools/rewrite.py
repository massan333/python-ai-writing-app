from google import genai


def rewrite_text(client: genai.Client, original_text: str, purpose: str, tone: str, instructions: str) -> str:
    instructions_part = f"\n- 追加指示: {instructions}" if instructions.strip() else ""

    prompt = f"""あなたはプロの編集者です。以下のテキストをリライトしてください。

## 元のテキスト
{original_text}

## リライトの条件
- 目的: {purpose}
- 文体・トーン: {tone}{instructions_part}

## 注意事項
- 元の意味・情報は保持する
- 指定されたトーンに合わせて自然に書き直す
- 読みやすさを向上させる

リライト後のテキスト:"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text


def proofread_text(client: genai.Client, text: str) -> str:
    prompt = f"""以下のテキストを校正してください。

## テキスト
{text}

## 出力形式
1. **修正箇所の指摘**: 誤字・脱字・文法ミスなどを箇条書きで列挙
2. **修正後のテキスト**: 全文を修正済みで出力

校正結果:"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text
