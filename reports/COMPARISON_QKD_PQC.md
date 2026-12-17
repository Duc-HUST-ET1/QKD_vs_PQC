# So sánh QKD/BB84 và PQC/ML-KEM-768

Các số đo trong tài liệu này thuộc mốc tổng hợp 15/12/2026. [Mốc chốt kỹ thuật 17/12](../docs/PROGRESS_LOG.md#mốc-chốt-kỹ-thuật-ngày-17122026) ghi số liệu tái lập, thống kê ML-KEM-768 trên Linux và vị trí gói bằng chứng kèm CSV gốc để dùng cho báo cáo cuối kỳ.

## Câu hỏi và phạm vi

Câu hỏi của dự án là QKD và PQC khác nhau thế nào về giả định bảo mật, hiệu năng thiết lập khóa và yêu cầu hạ tầng. Báo cáo này so sánh ba trục đó. Nó không xếp hạng bên nào nhanh hơn hoặc phù hợp hơn nói chung.

QKD là họ phương pháp phân phối khóa bằng kênh/trạng thái lượng tử; dự án chỉ mô phỏng BB84 ở mức bit/basis cổ điển. ML-KEM-768 là một KEM cụ thể trong họ PQC, chuẩn hóa ở NIST FIPS 203. Vì vậy, các số đo trong kho mã là đại diện có giới hạn của từng implementation/model, không phải phép so sánh toàn diện giữa mọi QKD và mọi PQC.

## So sánh theo câu hỏi nghiên cứu

| Trục | QKD trong dự án: BB84 giáo dục | PQC trong dự án: ML-KEM-768 | Cách diễn giải |
|---|---|---|---|
| Cơ sở bảo mật | Trực giác giao thức dựa vào tính chất đo các trạng thái lượng tử; chứng minh giao thức thực tế cần các giả định về protocol, thiết bị và hậu xử lý. | Bảo mật tính toán dựa trên bài toán module-lattice/Module-LWE theo FIPS 203; đây là giả định tính toán, không phải bảo đảm vô điều kiện. | Đây là hai loại giả định khác nhau; simulator và benchmark không chứng minh tính an toàn của triển khai nào. |
| Xác thực | Cần authenticated classical channel và bootstrap tin cậy phù hợp; kênh lượng tử không tự xác thực đối tác. | KEM thiết lập shared secret nhưng không tự xác thực danh tính peer hoặc transcript; ứng dụng cần giao thức xác thực. | Cả hai cần xác thực ở phạm vi hệ thống. Không mô tả ML-KEM như cơ chế authentication. |
| Bằng chứng hiệu năng trong repo | Cohort ngày 19/10/2026 có 140 trial, 14 setting × 10; đo QBER, sifted fraction và thời gian vòng lặp Python. QBER/sifting phản ánh mô hình bit; loop runtime không phải QKD key rate. | Run `mlkem_20261208T144927_f18a565f`: `pqcrypto 1.0.0`, Python 3.14.2, Windows 10 build 19043, 50 warm-up, 1.000 mẫu/thao tác. Median/p95 nearest-rank (µs): keygen 55,2/66,9; encapsulation 66,7/82,1; decapsulation 85,9/102,3. | Các phép đo có đại lượng, quy trình và tầng hệ thống khác nhau. Không so sánh trực tiếp trị số để kết luận bên nào nhanh hơn. Benchmark ML-KEM là latency primitive cục bộ, không gồm mạng/handshake. |
| Hạ tầng | Triển khai QKD cần thiết bị/kênh lượng tử và kênh cổ điển xác thực; chi phí, khoảng cách và điều kiện đường truyền phụ thuộc site. Mô hình repo không có thiết bị hay kênh quang. | ML-KEM dùng phép toán trên máy tính và trao đổi dữ liệu qua hạ tầng cổ điển; triển khai vẫn cần thư viện đúng, protocol authentication, bảo vệ endpoint và quản lý khóa. | Đây là khác biệt về yêu cầu và ràng buộc triển khai, không phải kết luận giải pháp nào luôn rẻ/dễ/phù hợp hơn. Repo chưa đo site, cost, distance hoặc vận hành. |
| Hậu xử lý / tích hợp | BB84 simulator không làm error correction, privacy amplification, finite-key analysis, composable proof hay key lifecycle. | Benchmark không làm handshake, xác thực peer, transcript binding hay key lifecycle của ứng dụng. | So sánh hệ thống đầy đủ cần đưa các lớp này vào cùng một kịch bản triển khai; phạm vi hiện tại chưa có. |

## Bằng chứng và giới hạn dữ liệu

- BB84: raw cohort `qkd_20261019T1509*.csv` (140 file/row) được kiểm tra và tổng hợp lại trong [báo cáo thí nghiệm BB84](QKD_BB84_EXPERIMENT.md) và [notebook review](bb84_cohort_review.ipynb). Mỗi setting có 10 trial. Ví dụ, Eve=1 cho mean QBER `0,250174 ± 0,001481`; noise 0,10 cho `0,099328 ± 0,001994`; loss 0,50 cho sifted fraction `0,249090 ± 0,001092`. Đây là mean ± sample SD trong mô hình, không phải hardware measurement. CSV không lưu hash commit producer; bằng chứng xác nhận số học/tái tính, không xác nhận đầy đủ provenance code.
- ML-KEM-768: run ID và thống kê nêu ở bảng trên được ghi trong [báo cáo tiến độ 08/12](PROGRESS_REPORT_2026-12-08.md). Raw CSV hiện có tại máy đo và bị Git ignore; CSV không chứa nội dung khóa/shared secret. Môi trường này khác các cohort lịch sử, nên không dùng chênh lệch latency giữa các cohort để rút ra xu hướng phiên bản.
- Các comparison CSV/PNG lịch sử được kiểm kê riêng tại [audit provenance](ARTIFACT_PROVENANCE_2026-12-15.md). Những trị số cũ không truy được raw/config/code đầy đủ không được dùng làm kết quả chính của báo cáo này.

## Kết luận phạm vi

Dự án cho phép đối chiếu loại giả định bảo mật, lớp xác thực cần có, các đại lượng hiệu năng hiện đo được và yêu cầu hạ tầng. Bằng chứng hiện có không tạo ra một thước đo tốc độ chung, vì vậy báo cáo không kết luận QKD hay PQC nhanh hơn. Việc chọn giải pháp trong thực tế phụ thuộc threat model, hạ tầng sẵn có, quy trình xác thực và key management, cùng phép đo end-to-end tại môi trường mục tiêu.

## Nguồn tham khảo

- NIST, [FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://csrc.nist.gov/pubs/fips/203/final). Trang tiêu chuẩn có planning note ngày 17/11/2025 về issue/errata; cần xem spreadsheet errata chính thức khi trích chi tiết thuật toán.
- NIST, [SP 800-227: Recommendations for Key-Encapsulation Mechanisms](https://csrc.nist.gov/pubs/sp/800/227/final), bản cuối tháng 09/2025.
- P. W. Shor và J. Preskill, [Simple Proof of Security of the BB84 Quantum Key Distribution Protocol](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.85.441), *Physical Review Letters* 85, 441 (2000). Nguồn về proof của giao thức, không chứng nhận simulator hoặc thiết bị trong repo.
