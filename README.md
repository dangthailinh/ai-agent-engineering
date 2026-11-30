# AIDEX · Thư viện kỹ năng AI

Thư viện tiếng Việt về các kỹ năng ứng dụng AI. Người đọc có thể chọn bài theo kỹ năng tại `ky-nang/` hoặc học lộ trình AI Agent Engineering theo chương. Danh mục kỹ năng nằm ở `content/skills.json`, mỗi nhóm trỏ tới bài bằng slug. Trình duyệt đọc HTML tĩnh, không cần khóa API.

## Cập nhật sau mỗi bài

1. Sửa bài tương ứng trong `content/roadmap.json`. Với bài đã học, thêm `sections` gồm các mục `title` và `paras` hoặc `steps`. Xóa `tasks` dự kiến. Thêm `summary` dưới dạng mảng đoạn văn để lưu bản tổng hợp của người học, và `sources` để ghi nguồn.
2. Đặt video MP4, ảnh bìa WebP và phụ đề tiếng Việt WebVTT cùng tên trong `docs/media/`. Điền tên tệp không có phần mở rộng vào trường `video`.
3. Chạy `python tools/build.py`. Từ thư mục repo, chạy `python -m http.server 8000 --directory docs` và mở http://localhost:8000 để kiểm tra. Các bài có `sections` sẽ xuất hiện trong bộ lọc **Đã đăng**.
4. Commit cả nội dung gốc, media lẫn HTML vừa tạo. Khi bản cập nhật được đẩy lên `main`, GitHub Pages xuất bản từ thư mục `/docs`.

Cả 25 bài trong 9 chương đã có nội dung. DH-102, các điều khoản sổ tay và số liệu trace là dữ liệu mẫu. Mỗi mục liên kết tới tài liệu gốc qua trường `refs` và danh mục `content/sources.json`. Mỗi chương chọn một nguồn mở đầu bằng `reading_start`; trang `tai-lieu/` tổng hợp các nguồn còn lại kèm đường dẫn về bài tương ứng. Có thể thêm sơ đồ bằng `flow`, bảng bằng `table`, câu tự kiểm bằng `check`, hoặc liên kết đến mốc video chuyên đề bằng `clip`.

Ba ví dụ Python trong `docs/vi-du/` vừa tải được vừa được nhúng nguyên văn khi dựng trang. Lab harness chạy offline bằng thư viện chuẩn Python. Hai video ngắn nằm trong repo. Video chuyên đề dung lượng lớn được phát từ GitHub Releases, chương và ảnh bìa nằm trong `docs/media/`.

## Tái tạo hình và video mở đầu

Bản xuất sẵn nằm trong `docs/assets` và `docs/media`. Để dựng lại, cài Pillow và imageio-ffmpeg rồi chạy `python tools/make_media.py`. Trên máy không có phông hệ thống phù hợp, đặt biến môi trường `COURSE_SANS` và `COURSE_SERIF` thành đường dẫn phông chữ có hỗ trợ tiếng Việt.
