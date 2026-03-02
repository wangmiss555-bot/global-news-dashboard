import streamlit as st
import feedparser
import trafilatura
from deep_translator import GoogleTranslator

# 设置页面布局
st.set_page_config(page_title="全球时事 - 全文版", page_icon="📰", layout="centered")
st.title("🌍 全球时事直通车 (全文版)")
st.write("自动抓取多个国际媒体源，并提取、翻译新闻全文。")
st.divider()

# 初始化翻译器
translator = GoogleTranslator(source='auto', target='zh-CN')

# 1. 扩充新闻源列表 (你可以随时在这里添加更多 RSS 链接)
rss_sources = [
    {"name": "联合国新闻", "url": "https://news.un.org/feed/subscribe/en/news/all/rss.xml"},
    {"name": "BBC 国际", "url": "http://feeds.bbci.co.uk/news/world/rss.xml"}
]

# 安全翻译函数：处理长文本（Google 翻译接口一次最多 5000 字符）
def safe_translate(text):
    if not text:
        return ""
    # 如果正文过长，截取前 4500 个字符进行翻译，避免报错
    if len(text) > 4500:
        text = text[:4500] + "...\n\n[由于长度限制，截断部分原文]"
    try:
        return translator.translate(text)
    except Exception as e:
        return f"翻译出错: {e}"

# 2. 遍历并抓取新闻
total_articles_to_show = 10  # 设定总共要展示的新闻数量
articles_fetched = 0

for source in rss_sources:
    st.markdown(f"### 📡 正在获取：{source['name']}")
    feed = feedparser.parse(source['url'])
    
    if feed.bozo != 0:
        st.warning(f"{source['name']} 节点访问失败，跳过。")
        continue

    # 每个源取前几条，凑够总数
    for entry in feed.entries:
        if articles_fetched >= total_articles_to_show:
            break
            
        title_en = entry.get('title', '无标题')
        link = entry.get('link', '')
        published = entry.get('published', '未知时间')
        
        # 3. 核心：使用 trafilatura 抓取网页全文
        downloaded = trafilatura.fetch_url(link)
        full_text_en = trafilatura.extract(downloaded) if downloaded else None
        
        # 如果无法抓取全文，则回退使用摘要
        if not full_text_en:
            full_text_en = entry.get('summary', '无法抓取该网页正文。')
            
        # 4. 执行翻译
        title_zh = safe_translate(title_en)
        full_text_zh = safe_translate(full_text_en)
        
        # 5. 网页 UI 渲染
        with st.container():
            st.subheader(title_zh)
            st.caption(f"来源: {source['name']} | 发布时间: {published}")
            
            # 使用 expander (折叠面板) 存放长篇正文，让页面看起来更像头条的信息流
            with st.expander("阅读中文全文"):
                st.write(full_text_zh)
                st.markdown(f"[🔗 原文链接]({link})")
                
            st.divider()
            
        articles_fetched += 1

    if articles_fetched >= total_articles_to_show:
        break

st.success("新闻抓取与翻译完毕！")