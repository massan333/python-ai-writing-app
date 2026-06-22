import os
import streamlit as st
from google import genai
from dotenv import load_dotenv

from tools.blog import generate_blog_article, generate_blog_outline
from tools.email_reply import generate_email_reply, generate_email_from_scratch
from tools.rewrite import rewrite_text, proofread_text
from tools.sns import generate_sns_post
from tools.summary import summarize_text, extract_key_points

load_dotenv()

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-title {
        font-size: 2rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0.25rem;
    }
    .sub-title {
        font-size: 1rem;
        color: #6b7280;
        margin-bottom: 2rem;
    }
    .stButton > button {
        width: 100%;
        background-color: #4f46e5;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.6rem 1.2rem;
        font-size: 1rem;
        font-weight: 600;
    }
    .stButton > button:hover {
        background-color: #4338ca;
    }
</style>
""", unsafe_allow_html=True)


def get_client():
    api_key = st.session_state.get("api_key") or os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


def sidebar():
    with st.sidebar:
        st.markdown("## ⚡ AI ライティングツール")
        st.markdown("---")

        api_key_env = os.getenv("GEMINI_API_KEY", "")
        if not api_key_env:
            st.markdown("### 🔑 API キー設定")
            api_key_input = st.text_input(
                "Gemini API Key",
                type="password",
                placeholder="AIza...",
                help=".env ファイルに GEMINI_API_KEY を設定するか、ここに入力してください。",
            )
            if api_key_input:
                st.session_state["api_key"] = api_key_input
                st.success("API キーを設定しました")
        else:
            st.success("✅ API キー設定済み")

        st.markdown("---")
        st.markdown("### 🛠️ ツール選択")
        tool = st.radio(
            "",
            [
                "🖊️ ブログ記事生成",
                "💌 メール作成・返信",
                "🪄 文章リライト",
                "🚀 SNS投稿文生成",
                "💡 文章要約",
            ],
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.caption("Powered by Gemini 2.0 Flash")
        return tool


def page_blog(client):
    st.markdown('<div class="main-title">🖊️ ブログ記事生成</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">テーマを入力するだけで、SEOを意識した記事を自動生成します。</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["記事を生成", "アウトラインを作成"])

    with tab1:
        col1, col2 = st.columns([1, 1])
        with col1:
            topic = st.text_area("記事のテーマ・タイトル *", placeholder="例: 初心者向け Python 入門ガイド", height=80)
            tone = st.selectbox("文体・トーン", ["です・ます調（丁寧）", "だ・である調（断定）", "カジュアル・フレンドリー", "専門的・権威的"])
        with col2:
            target = st.text_input("想定読者", placeholder="例: プログラミング初心者、20〜30代の会社員")
            length = st.selectbox("文字数", ["短め (800字)", "普通 (1500字)", "長め (3000字)"])
            keywords = st.text_input("SEOキーワード（任意）", placeholder="例: Python, 入門, 独学")

        if st.button("✨ 記事を生成する", key="gen_blog"):
            if not topic:
                st.warning("テーマを入力してください。")
            elif not client:
                st.error("API キーを設定してください。")
            else:
                with st.spinner("記事を生成中..."):
                    result = generate_blog_article(client, topic, tone, target, length, keywords)
                st.markdown("### 生成結果")
                st.markdown(result)
                st.download_button("📥 Markdownをダウンロード", result, file_name="blog_article.md", mime="text/markdown")

    with tab2:
        topic2 = st.text_area("記事のテーマ *", placeholder="例: リモートワークの生産性を上げる方法", height=80)
        target2 = st.text_input("想定読者 ", placeholder="例: リモートワーク中のビジネスパーソン")

        if st.button("📋 アウトラインを作成", key="gen_outline"):
            if not topic2:
                st.warning("テーマを入力してください。")
            elif not client:
                st.error("API キーを設定してください。")
            else:
                with st.spinner("アウトラインを作成中..."):
                    result = generate_blog_outline(client, topic2, target2)
                st.markdown("### 生成結果")
                st.markdown(result)


def page_email(client):
    st.markdown('<div class="main-title">💌 メール作成・返信</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">受信メールへの返信や、ゼロからのメール作成を支援します。</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["返信メールを作成", "新規メールを作成"])

    with tab1:
        original = st.text_area("受信メールの内容 *", placeholder="返信したいメールの本文を貼り付けてください...", height=150)
        col1, col2 = st.columns(2)
        with col1:
            intent = st.selectbox("返信の意図", ["承諾・了承", "丁重に断る", "質問・確認", "感謝を伝える", "報告・連絡", "依頼する"])
        with col2:
            tone = st.selectbox("文体", ["丁寧なビジネス敬語", "フレンドリーなビジネス", "カジュアル"])
        points = st.text_input("必ず含めたいポイント（任意）", placeholder="例: 来週木曜日に打ち合わせを提案する")

        if st.button("✉️ 返信文を生成する", key="gen_reply"):
            if not original:
                st.warning("返信するメールの内容を入力してください。")
            elif not client:
                st.error("API キーを設定してください。")
            else:
                with st.spinner("返信文を生成中..."):
                    result = generate_email_reply(client, original, intent, tone, points)
                st.markdown("### 生成結果")
                st.text_area("", result, height=300, key="reply_result")
                st.download_button("📥 テキストをダウンロード", result, file_name="email_reply.txt", mime="text/plain")

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            purpose = st.text_input("メールの目的 *", placeholder="例: 商談のアポイントを取る")
            recipient = st.text_input("送り先 *", placeholder="例: 取引先の営業担当者")
        with col2:
            tone2 = st.selectbox("文体 ", ["丁寧なビジネス敬語", "フレンドリーなビジネス", "カジュアル"])
        points2 = st.text_area("伝えたい内容 *", placeholder="例: 来月のプロジェクト開始に向けて、キックオフ打ち合わせの日程を調整したい", height=100)

        if st.button("✉️ メールを作成する", key="gen_new_email"):
            if not purpose or not recipient or not points2:
                st.warning("必須項目を入力してください。")
            elif not client:
                st.error("API キーを設定してください。")
            else:
                with st.spinner("メールを作成中..."):
                    result = generate_email_from_scratch(client, purpose, recipient, tone2, points2)
                st.markdown("### 生成結果")
                st.text_area("", result, height=300, key="new_email_result")
                st.download_button("📥 テキストをダウンロード", result, file_name="email_new.txt", mime="text/plain")


def page_rewrite(client):
    st.markdown('<div class="main-title">🪄 文章リライト・校正</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">既存の文章をブラッシュアップしたり、誤字脱字を修正します。</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["文章をリライト", "校正・チェック"])

    with tab1:
        original = st.text_area("リライトしたい文章 *", placeholder="改善したい文章を貼り付けてください...", height=180)
        col1, col2 = st.columns(2)
        with col1:
            purpose = st.selectbox("リライトの目的", ["読みやすさを向上", "よりフォーマルに", "よりカジュアルに", "SEO向けに最適化", "短く簡潔に", "より詳しく肉付け"])
        with col2:
            tone = st.selectbox("文体", ["です・ます調", "だ・である調", "カジュアル", "元のまま維持"])
        instructions = st.text_input("追加の指示（任意）", placeholder="例: 専門用語を避けて初心者にもわかりやすく")

        if st.button("🔄 リライトする", key="gen_rewrite"):
            if not original:
                st.warning("リライトする文章を入力してください。")
            elif not client:
                st.error("API キーを設定してください。")
            else:
                with st.spinner("リライト中..."):
                    result = rewrite_text(client, original, purpose, tone, instructions)
                col_before, col_after = st.columns(2)
                with col_before:
                    st.markdown("**元の文章**")
                    st.text_area("", original, height=250, disabled=True, key="before")
                with col_after:
                    st.markdown("**リライト後**")
                    st.text_area("", result, height=250, key="after")
                st.download_button("📥 リライト結果をダウンロード", result, file_name="rewritten.txt", mime="text/plain")

    with tab2:
        text = st.text_area("校正したい文章 *", placeholder="チェックしたい文章を貼り付けてください...", height=200)

        if st.button("🔍 校正する", key="gen_proof"):
            if not text:
                st.warning("校正する文章を入力してください。")
            elif not client:
                st.error("API キーを設定してください。")
            else:
                with st.spinner("校正中..."):
                    result = proofread_text(client, text)
                st.markdown("### 校正結果")
                st.markdown(result)


def page_sns(client):
    st.markdown('<div class="main-title">🚀 SNS投稿文生成</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">各SNSプラットフォームに最適化された投稿文を生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        platform = st.selectbox("プラットフォーム *", ["X (Twitter)", "Instagram", "Facebook", "LinkedIn", "Threads"])
        topic = st.text_area("投稿のテーマ・内容 *", placeholder="例: 新しいカフェをオープンしました。手作りスイーツが自慢です。", height=100)
    with col2:
        tone = st.selectbox("文体・トーン", ["フレンドリー・親しみやすい", "プロフェッショナル", "楽しい・ユーモラス", "感動的・共感を呼ぶ", "情報提供・教育的"])
        goal = st.selectbox("投稿の目的", ["認知度アップ", "エンゲージメント向上", "商品・サービスのPR", "集客・来店促進", "フォロワー増加"])
        hashtags = st.checkbox("ハッシュタグを追加する", value=True)

    if st.button("✨ 投稿文を生成する", key="gen_sns"):
        if not topic:
            st.warning("テーマを入力してください。")
        elif not client:
            st.error("API キーを設定してください。")
        else:
            with st.spinner("投稿文を生成中..."):
                result = generate_sns_post(client, platform, topic, tone, goal, hashtags)
            st.markdown("### 生成結果（3パターン）")
            st.markdown(result)
            st.download_button("📥 投稿文をダウンロード", result, file_name="sns_posts.txt", mime="text/plain")


def page_summary(client):
    st.markdown('<div class="main-title">💡 文章要約</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">長い文章を素早く要約し、重要なポイントを抽出します。</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["文章を要約", "重要ポイントを抽出"])

    with tab1:
        text = st.text_area("要約したい文章 *", placeholder="要約したい文章を貼り付けてください...", height=200)
        col1, col2, col3 = st.columns(3)
        with col1:
            length = st.selectbox("要約の長さ", ["3行以内", "100字程度", "300字程度", "500字程度"])
        with col2:
            format_type = st.selectbox("出力形式", ["文章形式", "箇条書き", "見出し付き"])
        with col3:
            purpose = st.selectbox("要約の目的", ["概要を把握する", "報告・共有用", "SNS用の紹介文", "メモ・記録用"])

        if st.button("📋 要約する", key="gen_summary"):
            if not text:
                st.warning("要約する文章を入力してください。")
            elif not client:
                st.error("API キーを設定してください。")
            else:
                with st.spinner("要約中..."):
                    result = summarize_text(client, text, length, format_type, purpose)
                st.markdown("### 要約結果")
                st.markdown(result)
                st.download_button("📥 要約をダウンロード", result, file_name="summary.txt", mime="text/plain")

    with tab2:
        text2 = st.text_area("ポイントを抽出したい文章 *", placeholder="分析したい文章を貼り付けてください...", height=200)

        if st.button("🔍 重要ポイントを抽出", key="gen_keypoints"):
            if not text2:
                st.warning("文章を入力してください。")
            elif not client:
                st.error("API キーを設定してください。")
            else:
                with st.spinner("分析中..."):
                    result = extract_key_points(client, text2)
                st.markdown("### 重要ポイント")
                st.markdown(result)


def main():
    tool = sidebar()
    client = get_client()

    if tool == "🖊️ ブログ記事生成":
        page_blog(client)
    elif tool == "💌 メール作成・返信":
        page_email(client)
    elif tool == "🪄 文章リライト":
        page_rewrite(client)
    elif tool == "🚀 SNS投稿文生成":
        page_sns(client)
    elif tool == "💡 文章要約":
        page_summary(client)


if __name__ == "__main__":
    main()
