# Agent Notes · AI Agent Engineering

Sổ tay tiếng Việt về xây dựng, kiểm thử và vận hành AI agent. Trang chính, từng bài, hình minh họa, video MP4 và phụ đề được lưu trong repo. Trình duyệt đọc HTML tĩnh, không cần khóa API.

## Cập nhật sau mỗi bài

1. Sửa bài tương ứng trong `content/roadmap.json`. Với bài đã học, thêm `sections` gồm các mục `title` và `paras` hoặc `steps`. Xóa `tasks` dự kiến. Thêm `summary` dưới dạng mảng đoạn văn để lưu bản tổng hợp của người học, và `sources` để ghi nguồn.
2. Đặt video MP4, ảnh bìa WebP và phụ đề tiếng Việt WebVTT cùng tên trong `docs/media/`. Điền tên tệp không có phần mở rộng vào trường `video`.
3. Chạy `python tools/build.py`. Từ thư mục repo, chạy `python -m http.server 8000 --directory docs` và mở http://localhost:8000 để kiểm tra. Các bài có `sections` sẽ xuất hiện trong bộ lọc **Đã đăng**.
4. Commit cả nội dung gốc, media lẫn HTML vừa tạo. Khi bản cập nhật được đẩy lên `main`, GitHub Pages xuất bản từ thư mục `/docs`.

Bài mở đầu là tài liệu biên soạn cho lộ trình. Đơn DH-102 là ví dụ minh họa. Tám bài còn lại bắt đầu ở trạng thái đề cương.

## Tái tạo hình và video mở đầu

Bản xuất sẵn nằm trong `docs/assets` và `docs/media`. Để dựng lại, cài Pillow và imageio-ffmpeg rồi chạy `python tools/make_media.py`. Trên máy không có phông hệ thống phù hợp, đặt biến môi trường `COURSE_SANS` và `COURSE_SERIF` thành đường dẫn phông chữ có hỗ trợ tiếng Việt.
