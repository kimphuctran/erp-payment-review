# Kiểm tra thanh toán trong hệ thống ERP

[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

**Kim Phuc Tran · 2026**

*When Should an ERP Payment Review List Change? Human Verification, Supplier Continuity and the Value of Revising Cyber-Risk Decisions*

Sau các bước kiểm tra bắt buộc, nhóm còn đủ thời gian kiểm tra thủ công 8 trong số 48 khoản thanh toán. Nên chọn những khoản nào? Trình mô phỏng so sánh danh sách hiện tại với các phương án khả thi. Mô hình chỉ đề xuất thay đổi khi cận dưới của lợi ích kỳ vọng dương với ngân sách bất định chung đã chọn. Mọi phương án đều tuân thủ giới hạn năng lực, số mục tối đa được thay và yêu cầu bảo vệ nhà cung cấp trọng yếu.

![Mô phỏng trên một lô thanh toán giả lập](docs/images/payment-review.png)

## Thử thay đổi danh sách

Mở `index.html` trong trình duyệt hiện đại hoặc chạy `python -m http.server 8000` tại thư mục này. Thử thay ngân sách bất định, giới hạn số mục được thay hoặc giả định về hiệu quả kiểm tra. Công cụ dùng được ngoại tuyến.

Trong ví dụ ban đầu, các khoản **24 và 38** thay cho **11 và 16**. Lợi ích danh nghĩa 549,36 € trừ đi phần dự phòng bất định 452,52 € cho cận dưới có điều kiện **96,84 €**. Với cùng ngân sách, không phép thay đơn lẻ nào đạt cận dưới dương. Số nhà cung cấp trọng yếu trong danh sách vẫn là một.

## Tái lập và kiểm tra phép tính

```bash
python -m pip install -r requirements.txt
python verify.py
python reproduce.py
```

`verify.py` đối chiếu kết quả tối ưu với phép vét cạn trên các bài toán nhỏ. `reproduce.py` tạo lại nghiên cứu mô phỏng và các so sánh ghép cặp, cần nhiều thời gian tính toán hơn ví dụ tương tác.

- `experiment.py` sinh rủi ro giả lập, tách khâu ước lượng và hiệu chuẩn rồi đánh giá quy tắc quyết định.
- `feedback.py` nghiên cứu cách ước lượng hiệu quả kiểm tra.
- `figures.py` tạo hình từ dữ liệu CSV.
- `js/model.js` chạy quy tắc quyết định trong trình duyệt trên dữ liệu của `js/example.js`.

```bash
node tests/model.test.js
```

Các phép kiểm tra bằng Python và ví dụ trên trình duyệt được chạy độc lập. Cận dưới phụ thuộc vào tập bất định đã chọn. Các khoản tiết kiệm là giá trị mô phỏng. Công cụ không chứa giao dịch thật hay mã định danh ngân hàng, không kết nối ERP đang vận hành và không phê duyệt thanh toán.

[Xem nghiên cứu riêng về gộp kết quả kiểm toán](pooled-audits/README.vi.md)
