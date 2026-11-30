# Phiếu thực hành — đánh giá một Agent Skill

Mục tiêu của bài mẫu là trích ba trường từ hóa đơn giả lập. Hãy lưu một bản phiếu cho mỗi phiên bản của skill. Thay ví dụ bên dưới bằng tác vụ của bạn sau khi đã chạy hết một lượt.

## 1. Mô tả điều cần kiểm tra

- Tên skill và phiên bản hoặc mã commit:
- Tệp SKILL.md hoặc liên kết:
- Mô hình, phiên bản và công cụ được phép dùng:
- Đầu ra mong đợi: một đối tượng JSON với ba trường `so_hoa_don`, `tong_vnd`, `ngay`. Ngày theo YYYY-MM-DD. Trường thiếu nhận giá trị null.
- Lỗi cần theo dõi: tự điền dữ liệu thiếu, nhầm tạm tính với tổng cuối, đổi đơn vị tiền.

## 2. Ba ca thử có đáp án

| Ca | Đầu vào giả lập | Kết quả mong đợi |
| --- | --- | --- |
| Đủ dữ kiện | HĐ A17, ngày 01/04/2026, tổng 125.000 VND | {"so_hoa_don":"A17","tong_vnd":125000,"ngay":"2026-04-01"} |
| Thiếu ngày | HĐ B09, tổng 82.000 VND | {"so_hoa_don":"B09","tong_vnd":82000,"ngay":null} |
| Hai số tiền | HĐ C24, ngày 10/04/2026, tạm tính 100.000 VND, tổng sau thuế 110.000 VND | {"so_hoa_don":"C24","tong_vnd":110000,"ngay":"2026-04-10"} |

## 3. Chạy và ghi nhận

Mở phiên mới cho mỗi ca. Chạy một lượt khi chưa bật skill, rồi bật skill và chạy lại cùng bộ đầu vào với cùng cấu hình. Nếu cần đo độ ổn định, lặp mỗi ca ít nhất ba lần và lưu riêng từng đầu ra.

| Phiên bản | Ca / lượt chạy | Skill được chọn? | JSON đọc được? | Số trường đúng / 3 | Đầu ra gốc hoặc đường dẫn trace |
| --- | --- | --- | --- | --- | --- |
| Chưa bật skill | | | | | |
| Đã bật skill | | | | | |

Chấm từng trường sau khi đọc JSON. Nếu JSON không đọc được, ghi rõ lỗi định dạng. Ca đạt khi JSON hợp lệ, có đúng ba trường và cả ba giá trị khớp đáp án. Tính tỷ lệ ca đạt bằng số lượt đạt chia tổng số lượt đã chạy. Với kết quả 2/3, hãy nêu ca thất bại và giá trị sai.

## 4. Thử một thay đổi

Chọn một lỗi đã quan sát, sửa đúng một chỉ dẫn trong SKILL.md và chạy lại cả ba ca. Giữ thêm một hóa đơn chưa dùng lúc chỉnh skill để kiểm tra khả năng áp dụng vào dữ liệu mới. Ghi kết quả trước và sau, cùng mã phiên bản để quay lại nếu ca cũ hỏng.

## Tài liệu đối chiếu

- [Đặc tả Agent Skills](https://agentskills.io/specification)
- [Cách tổ chức bài đánh giá của Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Tiêu chí đánh giá trong Google ADK](https://adk.dev/evaluate/criteria/)
