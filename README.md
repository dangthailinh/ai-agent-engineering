# AIDEX · Thư viện kỹ năng AI

Thư viện tiếng Việt về các kỹ năng ứng dụng AI. Người đọc có thể chọn bài theo kỹ năng tại `ky-nang/` hoặc học lộ trình AI Agent Engineering theo chương. Danh mục kỹ năng nằm ở `content/skills.json`, mỗi nhóm trỏ tới bài bằng slug. Trình duyệt đọc HTML tĩnh, không cần khóa API.

## Cập nhật sau mỗi bài

1. Sửa bài tương ứng trong `content/roadmap.json`. Với bài đã học, thêm `sections` gồm các mục `title` và `paras` hoặc `steps`. Xóa `tasks` dự kiến. Thêm `summary` dưới dạng mảng đoạn văn để lưu bản tổng hợp của người học, và `sources` để ghi nguồn.
2. Đặt video MP4, ảnh bìa WebP và phụ đề tiếng Việt WebVTT cùng tên trong `docs/media/`. Điền tên tệp không có phần mở rộng vào trường `video`.
3. Chạy `python tools/build.py`. Từ thư mục repo, chạy `python -m http.server 8000 --directory docs` và mở http://localhost:8000 để kiểm tra. Các bài có `sections` sẽ xuất hiện trong bộ lọc **Đã đăng**.
4. Commit cả nội dung gốc, media lẫn HTML vừa tạo. Khi bản cập nhật được đẩy lên `main`, GitHub Pages xuất bản từ thư mục `/docs`.

Cả 25 bài trong 9 chương đã có nội dung. DH-102, các điều khoản sổ tay và số liệu trace là dữ liệu mẫu. Mỗi mục liên kết tới tài liệu gốc qua trường `refs` và danh mục `content/sources.json`. Mỗi chương chọn một nguồn mở đầu bằng `reading_start`; trang `tai-lieu/` tổng hợp các nguồn còn lại kèm đường dẫn về bài tương ứng. Có thể thêm sơ đồ bằng `flow`, bảng bằng `table`, câu tự kiểm bằng `check`, hoặc liên kết đến mốc video chuyên đề bằng `clip`.

Ba ví dụ Python trong `docs/vi-du/` vừa tải được vừa được nhúng nguyên văn khi dựng trang. Lab harness chạy offline bằng thư viện chuẩn Python. Hai video ngắn nằm trong repo. Video chuyên đề dung lượng lớn được phát từ GitHub Releases, chương và ảnh bìa nằm trong `docs/media/`.

## Bản tin AI

Trang `ban-tin/` đọc danh mục tĩnh cùng tên miền. GitHub Actions chạy `refresh-feed.yml` vào phút 23 mỗi 6 giờ (UTC), hoặc chạy thủ công từ Actions. Workflow lưu bản cập nhật vào Git rồi yêu cầu Pages dựng lại thư mục `docs`. Trên máy cá nhân, chạy `python tools/refresh_feed.py` trước `python tools/build.py` để tải dữ liệu mới.

Chỉnh nguồn tự động trong `content/feed-sources.json` và tài nguyên do biên tập viên chọn trong `content/feed-picks.json`. Bộ thu đọc RSS, Atom và danh mục skill chính thức song song. Nó lấy tối đa 12 mục phù hợp từ đầu mỗi feed trong một lượt, giữ mục từng thấy theo URL và giữ bản trước của từng nguồn khi mạng lỗi. Ngày ghi nhận skill là thời điểm AIDEX thấy thư mục hoặc phiên bản mới. Tệp `docs/ban-tin/kho.json` lưu thông tin tra cứu và liên kết gốc. Tệp hướng dẫn, hình minh họa và ví dụ AIDEX có đường tải riêng. Dấu lưu cá nhân dùng localStorage. Liên kết X mở tài khoản chính thức của tác giả.

Mỗi mục trong bản tin có một địa chỉ đọc cố định tại `ban-tin/doc/<id>/`, được dựng cùng lượt cập nhật kho. Hai tệp `content/reader-notes.json` và `content/reader-media-releases.json` lưu phần biên soạn tiếng Việt theo ID. Mục mới dùng phần giới thiệu của nhà xuất bản nếu có và dẫn tới nội dung nền trong lộ trình. Tài liệu AIDEX được hiển thị trực tiếp. Khi người đọc mở toàn văn Markdown, trình duyệt lấy bản hiện tại từ kho chính thức của tác giả và trình bày bằng markdown-it 15.0.3. Các ghi chú phát hành có liên kết đến giấy phép của dự án.

## Tái tạo hình và video mở đầu

Bản xuất sẵn nằm trong `docs/assets` và `docs/media`. Để dựng lại, cài Pillow và imageio-ffmpeg rồi chạy `python tools/make_media.py`. Trên máy không có phông hệ thống phù hợp, đặt biến môi trường `COURSE_SANS` và `COURSE_SERIF` thành đường dẫn phông chữ có hỗ trợ tiếng Việt.
