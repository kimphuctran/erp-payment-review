# Khi nào nên điều chỉnh danh sách kiểm tra thanh toán ERP? Kết quả kiểm toán gộp và giới hạn tổn thất do sự cố

[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

**Kim Phuc Tran** · **Đang phản biện**

[Tải bảng điều khiển](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html) · [Mô hình](results/score_limits.csv) · [So sánh ghép cặp](results/score_paired.csv) · [Kiểm toán](results/heterogeneity.csv) · [Giới hạn](results/guard.csv)

Bộ phận ngân quỹ đã chọn 8 trong 48 khoản thanh toán để kiểm tra. Có nên chuyển một lượt kiểm tra sang khoản khác? Một thay đổi có thể giảm chi phí kiểm tra nhưng làm tăng tổn thất kỳ vọng do gian lận. Sau khi tải, mở `index.html` để dùng bốn chế độ xem ngoại tuyến. Có thể đổi mô hình, chênh lệch tỷ lệ thành công và mức tăng tổn thất kỳ vọng cho phép. Công cụ không có chức năng duyệt thanh toán.

[![Sáu mô hình trên 4.000 lô mô phỏng](dashboard.jpg)](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html)

## Chọn khoản thanh toán

Sáu phương pháp cùng đặt mục tiêu không tăng tổn thất kỳ vọng do sự cố trên 4.000 lô mô phỏng trong 40 lần lặp độc lập. Hai phương pháp cuối dùng cùng một mô hình logistic được đặc tả đúng.

| Phương pháp | Danh sách thay đổi | Tăng tổn thất kỳ vọng do sự cố | Tăng tổng chi phí kỳ vọng | Lợi ích trung bình mỗi lô |
| --- | ---: | ---: | ---: | ---: |
| 5 nhóm | 1.097 | 477 | 368 | 37,47 € |
| 10 nhóm | 107 | 25 | 20 | 8,14 € |
| 20 nhóm | 1 | 0 | 0 | 0,19 € |
| Bỏ biến tương tác | 0 | 0 | 0 | 0,00 € |
| Cận riêng lẻ | 17 | 0 | 0 | 2,75 € |
| Cận theo cặp | 162 | 0 | 0 | 20,35 € |

Khi chia năm nhóm, tổn thất kỳ vọng do sự cố tăng trong 43,5% số lần điều chỉnh. Bộ tối ưu thêm khoản có rủi ro dưới trung bình của nhóm và loại khoản có rủi ro cao hơn. Chia nhóm nhỏ hơn làm giảm số quan sát dùng để ước lượng trong mỗi nhóm.

Hai khoản thanh toán phụ thuộc vào cùng các tham số ước lượng. Cận theo cặp khai thác sai số chung này khi đánh giá tỷ số rủi ro. Mỗi phép thay đơn lẻ khả thi được so với danh sách tốt nhất tìm được theo các khoảng riêng. Mức cải thiện trung bình ghép cặp là **17,61 € mỗi lô**, tính cả lô giữ nguyên, với khoảng Monte Carlo 95% từ 9,97 đến 25,24 €. Không ghi nhận tăng tổn thất kỳ vọng do sự cố trong 162 lần thay đổi. Kết quả phụ thuộc vào mô hình và tính ổn định của điều kiện kiểm toán.

## Ba chế độ xem khác

- **Thay một khoản.** Khi tỷ lệ thành công gộp là 70%, lợi ích giảm từ 580 € xuống −200 € nếu chênh lệch tăng từ −40 đến +40 điểm phần trăm. Khi tỷ lệ bằng nhau, lợi ích ròng là 190 € nhưng tổn thất kỳ vọng tăng 70 €. Thử đổi giới hạn từ 0 € lên 100 €.
- **Kiểm toán.** Sáu chính sách trong ba kịch bản theo nhóm cho thấy cùng 473 quyết định theo giả định tỷ lệ bằng nhau có thể sinh lợi ích trung bình dương hoặc âm.
- **Giới hạn.** Phép thử bổ sung chỉ dùng số tiền và tháng của [219 giao dịch công khai](SOURCES.csv). Sự cố, kiểm tra và kết quả đều được mô phỏng. Thí nghiệm dùng euro và bảng Anh có thiết kế khác nhau.

Hai thí nghiệm cuối dùng 80 lần lặp độc lập. Ví dụ thay một khoản được tính trực tiếp. Các màn hình khác cho phép xuất dữ liệu nhúng ra CSV.

## Tái lập với Python 3.12

```bash
python -m pip install -r requirements.txt
python reproduce.py
python refresh_interface.py
```

Trong môi trường mới, các lệnh trên cài đúng phiên bản thư viện, tạo lại 43 tệp kết quả và sáu hình rồi cập nhật bảng điều khiển ngoại tuyến. Trình mô phỏng ở thư mục gốc hoạt động độc lập.

Kiểm tra nhanh bằng `python check_pair.py` và `node interface.test.cjs`. Python tính lại chênh lệch trên 40 lần lặp, kiểm tra 100.000 bất đẳng thức về tỷ số rủi ro và thử 250 phép thay với 256 lượt rút mẫu mỗi phép.

- [continuous_limits.py](continuous_limits.py) · [check_pair.py](check_pair.py) — các cận và so sánh ghép cặp
- [route.py](route.py) · [check_route.py](check_route.py) — tìm kiếm có ràng buộc
- [audited.py](audited.py) · [heterogeneity.py](heterogeneity.py) · [guard.py](guard.py) — kiểm toán và giới hạn
- [common_tiers.py](common_tiers.py) · [exact_tier.py](exact_tier.py) — nhóm rủi ro
- [robustness.py](robustness.py) · [extended.py](extended.py) — độ bền vững và độ bao phủ
- [threshold.py](threshold.py) · [paired_limits.py](paired_limits.py) — ngưỡng
- [matched_timing.py](matched_timing.py) · [milp_checks.py](milp_checks.py) — thời gian tính và bộ giải
- [outputs.csv](outputs.csv) · [SOURCES.csv](SOURCES.csv) — kết quả và nguồn dữ liệu
