import asyncio, json, hashlib, re, time
from pathlib import Path
from typing import List, Dict
from playwright.async_api import async_playwright

DADE_URL = "https://www.nyp.edu.sg/student/study/schools/engineering/diploma-AI-data-engineering"

def clean_text(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    drop_phrases = [
        "Switch roles to view website content", "Don't show this again", "Got it",
        "Skip to content", "Previous slide", "Next slide", "Button", "Open Dialog",
        "Close", "Select a section", "Scroll to explore", "About this course Button",
        "Course structure Button", "Course Curriculum", "Apply to this course",
        "Go to School of Engineering", "You may also be interested in",
    ]
    for p in drop_phrases:
        t = t.replace(p, "")
    return re.sub(r"\s{2,}", " ", t).strip()

def is_noise(t: str) -> bool:
    if not t or len(t) < 40:
        return True
    noise_patterns = [
        r"\bSchool of (Applied Science|Business Management|Design & Media|Health & Social Sciences|Information Technology)\b",
        r"\bCommon Programme\b",
        r"\bDiploma in (Applied AI & Analytics|Business Management|Cloud Engineering)\b",
        r"\bSingapore Computer Society\b",   # exclude SCS
    ]
    return any(re.search(p, t, flags=re.I) for p in noise_patterns)

def hash_str(s: str) -> str:
    import hashlib
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]

def chunk_text(text: str, max_tokens: int = 700):
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)
    chunks, cur, cur_len = [], [], 0
    for sent in sentences:
        l = max(1, len(sent)//4)
        if cur_len + l > max_tokens and cur:
            chunks.append(" ".join(cur).strip())
            cur, cur_len = [], 0
        cur.append(sent)
        cur_len += l
    if cur:
        chunks.append(" ".join(cur).strip())
    return chunks

def make_record(section: str, heading: str, body: str, source: str):
    text = clean_text(body)
    if not text or is_noise(text):
        return {}
    return {
        "id": hash_str(f"{section}|{heading}|{text[:80]}"),
        "section": section,
        "heading": heading,
        "text": text,
        "source_url": source,
        "ts": int(time.time())
    }

async def scrape():
    out_path = Path("data/meta.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--no-sandbox"])
        page = await browser.new_page()
        await page.goto(DADE_URL, wait_until="domcontentloaded")

        assert "diploma-AI-data-engineering" in page.url, "Wrong page routed"

        for sel in ['button:has-text("Got it")', 'button[aria-label="Close"]', 'text=Don\'t show this again']:
            try:
                el = await page.wait_for_selector(sel, timeout=1500)
                await el.click()
            except:
                pass

        main_sel_candidates = [
            "main article", "article#main-content", "div#main-content", "main"
        ]
        main = None
        for s in main_sel_candidates:
            try:
                main = await page.wait_for_selector(s, timeout=5000)
                if main:
                    break
            except:
                continue
        if not main:
            raise RuntimeError("Could not find main content container")

        toggle_selectors = [
            "button:has-text('Expand')",
            "button:has-text('Year 1')",
            "button:has-text('Year 2')",
            "button:has-text('Year 3')",
            "button:has-text('Opportunities')",
            "[aria-expanded='false']",
            "[data-accordion-trigger]"
        ]
        for sel in toggle_selectors:
            buttons = await page.query_selector_all(sel)
            for b in buttons:
                try:
                    aria_expanded = await b.get_attribute("aria-expanded")
                    if aria_expanded == "false" or aria_expanded is None:
                        await b.click()
                        await page.wait_for_timeout(200)
                except:
                    pass

        rm_selectors = [
            "nav", "footer", ".breadcrumbs", ".slider", "[role='navigation']",
            ".slick-slider", ".carousel", ".tabs", ".sr-only", ".visually-hidden",
            "aside", ".social-share", ".cta", ".btn", ".button"
        ]
        for sel in rm_selectors:
            await page.evaluate("""(sel) => {
                document.querySelectorAll(sel).forEach(n => n.remove());
            }""", sel)

        blocks = await page.evaluate(
            """() => {
                const within = (root, sel) => Array.from(root.querySelectorAll(sel));
                const root = document.querySelector('article#main-content') || document.querySelector('main article') || document.querySelector('div#main-content') || document.querySelector('main');
                const hs = within(root, 'h1, h2, h3, h4');
                const data = [];
                for (let i=0;i<hs.length;i++){
                    const h = hs[i];
                    const heading = h.textContent.trim();
                    let nxt = h.nextElementSibling;
                    let text = [];
                    while(nxt && !/H[1-4]/.test(nxt.tagName)){
                        const tag = nxt.tagName.toLowerCase();
                        if (['p','ul','ol','li','section','div'].includes(tag)) {
                            const t = nxt.textContent.replace(/\\s+/g,' ').trim();
                            if (t && t.length > 10) text.push(t);
                        }
                        nxt = nxt.nextElementSibling;
                    }
                    if (text.length){
                        data.push({ heading, text: text.join(' ') });
                    }
                }
                return data;
            }"""
        )

        allowlist = [
            "Diploma in AI & Data Engineering", "Introduction", "About this course",
            "Course structure", "Course Curriculum", "Year 1", "Year 2", "Year 3",
            "Opportunities", "Partners", "Testimonials", "Facilities",
            "Minimum entry requirements", "Post-graduation options", "Contact us",
            "For enquiries", "Apply to this course"
        ]
        records = []
        for blk in blocks:
            heading = blk.get("heading", "")
            body = blk.get("text", "")
            keep_loose = bool(re.search(r"\b(AI|Data|Engineering|Internship|Competency|Canvases|WIU|Modules|Machine Learning|Deep Learning|Computer Vision|NLP|IoT|Automation|Facilities|Partners)\b", heading + " " + body, flags=re.I))
            if heading in allowlist or keep_loose:
                for ch in chunk_text(body, max_tokens=600):
                    rec = make_record(section="DADE", heading=heading, body=ch, source=DADE_URL)
                    if rec:
                        records.append(rec)

        seen = set()
        unique = []
        for r in records:
            h = hash_str(r["text"])
            if h in seen:
                continue
            seen.add(h)
            unique.append(r)

        final = [r for r in unique if not is_noise(r["text"])]

        with out_path.open("w", encoding="utf-8") as f:
            json.dump(final, f, ensure_ascii=False, indent=2)

        await browser.close()
        print(f"? Saved {len(final)} clean DADE chunks to {out_path}")

if __name__ == "__main__":
    asyncio.run(scrape())
