"""Static landing page and fallback reading list for AIDEX's source collection."""
from html import escape
import json

from layout import intro
from feed_reader import render_readers

def feed_page(write, root):
    data = json.loads((root / "docs/ban-tin/kho.json").read_text(encoding="utf-8"))
    render_readers(write, root, data)
    picks = [r for r in data["items"] if r["id"].startswith("desk-")]
    stories = sorted((r for r in data["items"] if r.get("published")), key=lambda r: r["published"], reverse=True)
    def entry(item):
        href = "doc/" + item["id"] + "/"
        return f'<li><a href="{escape(href)}">{escape(item["title"])}</a></li>'
    first = picks[:3] + stories[:8]
    shown = {r["id"] for r in first}
    rest = [r for r in data["items"] if r["id"] not in shown]
    fallback = ('<section id="feed-fallback" class="chapter"><h2>Tài nguyên đọc ngay</h2><ul>' +
                ''.join(map(entry, first)) + '</ul><details><summary>Xem phần còn lại của kho</summary><ul>' +
                ''.join(map(entry, rest)) + '</ul></details></section>')
    desc = "Chọn tiêu đề để đọc bài, xem video hoặc mở hướng dẫn ngay trên AIDEX. Lọc theo nguồn và lưu những mục muốn đọc tiếp."
    practice = """
<section class="feed-desk" id="thuc-hanh" aria-labelledby="desk-heading"><div><h2 id="desk-heading">Thử viết skill xử lý hóa đơn</h2>
<p>Viết một skill trích dữ liệu hóa đơn, rồi kiểm tra xem nó có điền nhầm trường còn thiếu hay không.</p></div>
<ol><li><a href="doc/desk-7/">Đọc cấu trúc SKILL.md</a></li>
<li><a href="doc/8a7784776c1d7d1da2d9eec1/">Đọc hướng dẫn viết skill</a></li>
<li><a href="doc/desk-2/">Mở phiếu thử 3 ca →</a></li></ol></section>
<details class="feed-reading"><summary>Đọc cùng OpenAI, Google và Anthropic · Đánh giá một agent</summary>
<p>Giả sử agent trả lời “Đã cập nhật hóa đơn”. Làm sao biết tác vụ đã thành công?</p><ul>
<li>Chuẩn bị một bộ đầu vào có đáp án, gồm cả hóa đơn đủ trường và hóa đơn thiếu ngày. Giữ lại ca gây lỗi để chạy lại sau mỗi lần sửa. <a href="https://developers.openai.com/api/docs/guides/evaluation-best-practices/">OpenAI · Thiết kế bộ đánh giá ↗</a></li>
<li>Nếu tác vụ bắt buộc phải gọi công cụ cập nhật, ghi lại tên công cụ và đối số. Google ADK có tiêu chí đối chiếu chuỗi gọi công cụ với chuỗi mong đợi. <a href="https://adk.dev/evaluate/criteria/">Google ADK · Tiêu chí đánh giá ↗</a></li>
<li>Đọc lại bản ghi hóa đơn sau khi agent kết thúc. Bản ghi đã thay đổi mới là bằng chứng tác vụ hoàn tất. Anthropic phân biệt kết quả trong môi trường với các bước agent đã thực hiện. <a href="https://www.anthropic.com/research/demystifying-evals-for-ai-agents">Anthropic · Đánh giá kết quả ↗</a></li></ul>
<p><a href="../bai/eval-harness/">Thực hành với bài eval harness của AIDEX →</a></p></details>"""
    body = intro("../", "Bản tin AI", desc) + """
<p id="feed-message" role="status" aria-live="polite"></p>
<div id="feed-tools" hidden>
<div class="feed-toolbar"><h2>Kho cập nhật</h2><button class="feed-button" id="feed-refresh" type="button">↻ Làm mới</button></div>
<div class="feed-sync"><span id="feed-checked"></span> · <a href="#nguon">Xem nguồn</a> · <a href="#thuc-hanh">Góc thực hành</a></div>
<form id="feed-filters" role="search" aria-label="Lọc kho cập nhật">
<label class="feed-query">Tìm trong kho<input type="search" id="feed-search" placeholder="Ví dụ: harness, video, PDF" autocomplete="off"></label>
<div class="feed-filter-row"><label>Định dạng<select id="feed-kind"></select></label>
<label>Sắp xếp<select id="feed-order"><option value="mix">Khám phá nhiều nguồn</option><option value="new">Mới nhất</option></select></label></div>
<details id="feed-publishers"><summary>Chọn nguồn <span id="publisher-count"></span></summary><fieldset><legend class="sr">Nguồn được hiển thị</legend><div id="feed-checkboxes"></div></fieldset></details>
<label class="feed-only"><input type="checkbox" id="feed-saved"> Chỉ xem mục đã lưu <span id="saved-count"></span></label>
</form>
<p id="feed-count" class="feed-count" role="status"></p>
<ul id="feed-list" class="feed-list" aria-label="Tài nguyên AI"></ul>
<button id="feed-more" class="feed-button" type="button" hidden>Xem thêm</button>
<button id="feed-reset" class="feed-button" type="button" hidden>Xóa bộ lọc</button></div>
""" + fallback + practice + """
<section class="feed-sources" id="nguon"><h2>Nguồn và lịch cập nhật</h2>
<p>AIDEX đọc các nguồn mỗi 6 giờ và lưu danh mục trên GitHub. Nút làm mới tải bản đã xuất bản gần nhất. Dấu lưu bài thuộc về trình duyệt trên thiết bị này.</p>
<ul id="feed-health"></ul><p><a href="kho.json" download="aidex-kho.json">Tải danh mục JSON ↓</a></p>
<h3>Theo dõi trên X</h3><p>Tài khoản chính thức để xem thông báo trực tiếp. Bài đăng X được mở trên nền tảng của tác giả.</p>
<p><a href="https://x.com/OpenAI">@OpenAI ↗</a> · <a href="https://x.com/AnthropicAI">@AnthropicAI ↗</a></p></section>
<script defer src="../assets/feed.js"></script>"""
    write("ban-tin/", "feed", "Bản tin AI", desc, '<main id="main" class="wrap feed">' + body + '</main>')
