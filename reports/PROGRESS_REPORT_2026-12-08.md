# Báo cáo tiến độ dự án QKD_vs_PQC

**Kỳ báo cáo:** 28/11–08/12/2026  
**Mốc trước:** nhật ký tiến độ ngày 27/11/2026  
**Ngày lập:** 08/12/2026  
**Nhánh:** `feature/qkd`  
**HEAD:** `5e54b6f` — `Merge branch 'main' into feature/qkd`  
**Trạng thái GitHub:** không có pull request đang mở tại thời điểm kiểm tra.  
**Trạng thái worktree:** có thay đổi tài liệu, notebook và báo cáo mới chưa commit; không commit hoặc push trong kỳ rà soát này.

## 1. Tóm tắt điều hành

Trong kỳ này, nhóm đã tái kiểm tra cohort BB84 140 trial bằng dữ liệu raw hiện có và chạy một benchmark ML-KEM-768 mới với backend `pqcrypto 1.0.0`.

- Cohort BB84 có 140 file, 140 dòng dữ liệu, 14 setting và 10 trial/setting. Số liệu tổng hợp trong báo cáo thí nghiệm khớp khi tính lại từ CSV.
- Backend ML-KEM-768 vượt capability check; shared-secret round trip thành công. Benchmark ghi 1.000 mẫu cho từng thao tác sau 50 warm-up.
- Bộ kiểm thử đạt **75 passed, 0 skipped** trên môi trường hiện tại.
- Những kết quả trên chỉ xác nhận tính nhất quán số liệu mô phỏng và latency primitive trong một môi trường cụ thể. Chúng không chứng minh an toàn QKD vật lý, không đo handshake/mạng và không đủ để kết luận giải pháp nào nhanh hơn hoặc phù hợp hơn cho triển khai.

## 2. Tiến triển so với mốc 27/11

| Workstream | Tiến triển trong kỳ | Trạng thái |
|---|---|---|
| BB84/QKD | Đọc và kiểm tra lại cohort `qkd_20261019T1509*.csv`, đối chiếu số đếm và tính lại mean/sample SD theo từng setting. | Phần đối chiếu số liệu đã hoàn tất; review khoa học độc lập vẫn còn mở. |
| ML-KEM-768 | Cài optional extra đã khai báo trong `pyproject.toml`, xác nhận API backend, chạy round trip và benchmark ba primitive. | Có một run mới đã kiểm chứng trên môi trường cục bộ. |
| Kiểm thử | Chạy toàn bộ suite sau khi backend khả dụng. | 75 passed, 0 skipped. |
| Tái lập và bàn giao | Tạo notebook đối chiếu BB84; cập nhật ngữ cảnh, nhật ký tiến độ và báo cáo BB84. | Notebook code đã kiểm tra, nhưng output/biểu đồ inline chưa được render trong phiên này. |
| Tích hợp | Kiểm tra nhánh và PR hiện tại. | Checkout vẫn ở `feature/qkd`; không có PR mở. |

## 3. Đối chiếu cohort BB84

### 3.1. Dữ liệu và kiểm tra toàn vẹn

Nguồn là 140 file `data/raw/qkd_20261019T1509*.csv`. Mỗi file có một dòng dữ liệu. Kiểm tra độc lập cho kết quả:

- Có 140 run ID và 140 seed duy nhất; có 14 cấu hình và 10 trial cho mỗi cấu hình.
- Các file có cùng một schema; không thiếu giá trị ở những trường bắt buộc.
- Không có dòng lặp theo `(seed, configuration)`.
- Không phát hiện sai lệch ở `received_signals + lost_signals = n_signals`, `error_bits ≤ sifted_bits ≤ received_signals`, `qber = error_bits / sifted_bits` hoặc `sifted_fraction = sifted_bits / n_signals`.

Không sinh dữ liệu BB84 mới và không chỉnh sửa raw CSV. CSV không lưu mã commit/hash của producer, vì vậy phép kiểm tra xác nhận tính nhất quán số học và khả năng tái tính, nhưng chưa xác nhận đầy đủ provenance của mã sinh dữ liệu.

### 3.2. QBER theo xác suất Eve

Mean ± sample SD qua 10 trial tại mỗi setting:

| Xác suất Eve | QBER quan sát | Kỳ vọng của mô hình |
|---:|---:|---:|
| 0,00 | 0,000000 ± 0,000000 | 0,000000 |
| 0,10 | 0,024797 ± 0,000563 | 0,025000 |
| 0,25 | 0,062529 ± 0,000914 | 0,062500 |
| 0,50 | 0,124582 ± 0,001083 | 0,125000 |
| 0,75 | 0,188014 ± 0,000906 | 0,187500 |
| 1,00 | 0,250174 ± 0,001481 | 0,250000 |

QBER quan sát tăng theo xác suất intercept-resend và gần với kỳ vọng 25% khi Eve chặn toàn bộ tín hiệu trong mô hình này.

### 3.3. QBER theo xác suất bit flip

| Xác suất bit flip | QBER quan sát | Kỳ vọng của mô hình |
|---:|---:|---:|
| 0,00 | 0,000000 ± 0,000000 | 0,000000 |
| 0,01 | 0,010178 ± 0,000472 | 0,010000 |
| 0,05 | 0,050358 ± 0,000660 | 0,050000 |
| 0,10 | 0,099328 ± 0,001994 | 0,100000 |
| 0,20 | 0,200168 ± 0,001228 | 0,200000 |

### 3.4. Mất tín hiệu và sifted fraction

| Xác suất mất | Tỷ lệ nhận trung bình | Sifted fraction quan sát | Sifted fraction kỳ vọng |
|---:|---:|---:|---:|
| 0,00 | 1,000000 | 0,499788 ± 0,001510 | 0,500000 |
| 0,10 | 0,899831 | 0,449430 ± 0,001335 | 0,450000 |
| 0,30 | 0,699848 | 0,349431 ± 0,001172 | 0,350000 |
| 0,50 | 0,499447 | 0,249090 ± 0,001092 | 0,250000 |
| 0,80 | 0,199682 | 0,099929 ± 0,000577 | 0,100000 |

Trong sweep loss, Eve và bit flip bằng 0 nên QBER bằng 0. Mất tín hiệu làm giảm tỷ lệ nhận và sifted fraction; đây là loss Bernoulli của simulator, không phải mô hình suy hao quang học.

## 4. Benchmark ML-KEM-768

### 4.1. Kiểm tra backend và phương pháp

- **Run ID:** `mlkem_20261208T144927_f18a565f`
- **Thuật toán/module:** ML-KEM-768, `pqcrypto.kem.ml_kem_768`
- **Backend:** `pqcrypto 1.0.0`; các callable `keygen`, `encaps`, `decaps` được xác nhận.
- **Kiểm tra đúng đắn:** capability self-test và round trip shared secret đạt; benchmark tiếp tục kiểm tra equality sau decapsulation.
- **Cấu hình:** 50 warm-up flow; 1.000 mẫu mỗi thao tác; 3.000 latency rows tổng cộng.
- **Môi trường:** Python 3.14.2; `Windows-10-10.0.19043-SP0`.
- **Kích thước được xuất:** public key 1.184 byte, secret key 2.400 byte, ciphertext 1.088 byte, shared secret 32 byte. CSV không chứa nội dung khóa hoặc shared secret.

### 4.2. Kết quả

Median và p95 nearest-rank được tính lại từ từng `latency_us` trong CSV; kết quả khớp các trường thống kê đã xuất.

| Thao tác | Số mẫu | Median (µs) | P95 (µs) |
|---|---:|---:|---:|
| Key generation | 1.000 | 55,2 | 66,9 |
| Encapsulation | 1.000 | 66,7 | 82,1 |
| Decapsulation | 1.000 | 85,9 | 102,3 |

Raw CSV mới là `data/raw/mlkem_20261208T144927_f18a565f.csv`. File được giữ local và bị `.gitignore` loại khỏi Git theo chính sách dữ liệu của repository.

Tài liệu tiến độ trước đây ghi các phép đo dùng `pqcrypto 0.4.0`, Python 3.13.14 và Windows build 26200. Run hiện tại khác backend, Python và platform; do đó không dùng các số này để khẳng định tốc độ đã tăng hoặc giảm. Kết quả hiện tại là timing primitive cục bộ, không bao gồm mạng, xác thực peer, protocol handshake hay quản lý khóa.

## 5. Kiểm thử và xác minh

Môi trường kiểm tra là `.venv`, Python 3.14.2 trên Windows.

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[mlkem]"
.\.venv\Scripts\python.exe scripts\run_pqc_benchmark.py
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

Kết quả test: **75 passed, 0 skipped trong 6,85 giây**. `git diff --check` sạch tại lần kiểm tra cuối. Dependency được cài trong virtual environment; không thay đổi dependency manifest.

Notebook [bb84_cohort_review.ipynb](./bb84_cohort_review.ipynb) có ba code cell kiểm tra dữ liệu, tổng hợp và vẽ biểu đồ. Các cell được kiểm tra cú pháp và chạy tuần tự bằng `.venv`; công cụ notebook trong phiên không render output cell, vì vậy cần mở và chạy notebook trong VS Code để hiển thị hình inline.

## 6. Trạng thái câu hỏi nghiên cứu và việc còn mở

| Câu hỏi/workstream | Kết luận hiện tại | Việc còn mở |
|---|---|---|
| Giả định và mô hình bảo mật | Tài liệu phân biệt mô hình BB84 giáo dục và giả định tính toán của ML-KEM; benchmark không phải security audit. | Cần reviewer khác kiểm tra mô hình, tài liệu tham khảo, xác thực kênh và phạm vi claim. |
| Hiệu năng thiết lập khóa | Đã có timing simulator BB84 và timing ba primitive ML-KEM. | Chưa đo handshake hoặc end-to-end; không so sánh trực tiếp hai loại timing. |
| Hạ tầng triển khai | Hiện chỉ có so sánh định tính theo điều kiện hạ tầng. | Chưa có dữ liệu site, chi phí, khoảng cách hoặc vận hành để xếp hạng một triển khai cụ thể. |
| Provenance artifact | Cohort BB84 được chọn theo prefix; benchmark mới gắn run ID, metadata và raw CSV local. | Cần hoàn thiện ánh xạ nguồn raw/config/code cho các bảng và hình cũ, đồng thời thống nhất cách chia sẻ raw CSV mới. |
| Tích hợp | Không có PR mở; nhánh hiện tại là `feature/qkd` tại `5e54b6f`. | Review/chọn lọc các nhánh cũ trước khi đề xuất merge; không nhập tự động. |

## 7. Kết luận

Trong kỳ 28/11–08/12, số liệu BB84 đã được đối chiếu lại từ 140 raw CSV và benchmark ML-KEM-768 mới đã chạy thành công với backend thật. Toàn bộ test suite đạt 75 passed, không còn test ML-KEM bị skip trong môi trường này.

Kết quả tăng khả năng tái lập cho hai workstream trong checkout hiện tại, nhưng không đóng các câu hỏi khoa học và triển khai còn lại. Review độc lập, provenance artifact lịch sử và phép đo end-to-end vẫn cần thực hiện trước khi đưa ra kết luận rộng hơn.

## 8. Tài liệu và dữ liệu liên quan

- [Ngữ cảnh dự án](../docs/PROJECT_CONTEXT.md)
- [Nhật ký tiến độ](../docs/PROGRESS_LOG.md)
- [Báo cáo thí nghiệm BB84](./QKD_BB84_EXPERIMENT.md)
- [Notebook đối chiếu cohort BB84](./bb84_cohort_review.ipynb)
- Raw ML-KEM run: `data/raw/mlkem_20261208T144927_f18a565f.csv` (local, ignored by Git)
- [Giao thức thí nghiệm](../docs/EXPERIMENT_PROTOCOL.md)
- [Từ điển dữ liệu](../docs/DATA_DICTIONARY.md)
