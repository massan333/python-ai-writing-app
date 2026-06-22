from google import genai


def summarize_text(client: genai.Client, text: str, length: str, format_type: str, purpose: str) -> str:
    length_map = {
        "3行以内": "3行以内で極めて簡潔に",
        "100字程度": "100字程度で",
        "300字程度": "300字程度で",
        "500字程度": "500字程度で",
    }
    length_instruction = length_map.get(length, "適切な長さで")

    format_instructions = {
        "文章形式": "自然な文章形式で",
        "箇条書き": "箇条書き（・）形式で要点を整理して",
        "見出し付き": "見出しと説明のセットで構造化して",
    }
    format_instruction = format_instructions.get(format_type, "文章形式で")

    prompt = f"""以下のテキストを要約してください。

## テキスト
{text}

## 要約の条件
- 長さ: {length_instruction}
- 形式: {format_instruction}
- 目的: {purpose}

要約:"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text


def extract_key_points(client: genai.Client, text: str) -> str:
    prompt = f"""以下のテキストから重要なポイントを抽出してください。

## テキスト
{text}

## 出力形式
- **重要度★★★**: 最も重要な点（1〜2項目）
- **重要度★★**: 重要な点（2〜3項目）
- **重要度★**: 補足情報（2〜3項目）

各項目は1〜2文で説明してください。"""

    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text
