# Báo cáo tiến độ tuần QKD_vs_PQC

**Kỳ báo cáo:** 09–15/12/2026
**Ngày lập:** 15/12/2026
**Mốc dữ liệu/thí nghiệm gần nhất:** 08/12/2026
**Hoạt động xác nhận trong kỳ:** rà soát câu hỏi nghiên cứu, đối chiếu bằng chứng và giới hạn, hoàn thiện báo cáo so sánh QKD/PQC và kiểm kê provenance artifact ngày 15/12. Không ghi nhận lần chạy benchmark hay test mới trong kỳ.
**Nhánh/HEAD:** `feature/qkd` / `1413a62ac644cf9776942b3516054cb41d613f29`
**PR mở:** 0 theo GitHub PR search
**Worktree tại thời điểm lập báo cáo:** có thay đổi tài liệu chưa commit từ phần rà soát trước trong cùng phiên; không có thay đổi mã nguồn hoặc dữ liệu.

## Câu hỏi nghiên cứu

README đặt câu hỏi: “QKD và PQC khác nhau như thế nào về giả định bảo mật và hiệu năng thiết lập khóa, và yêu cầu hạ tầng ảnh hưởng ra sao đến tính phù hợp khi triển khai?” Câu hỏi được xem như ba trục liên kết:

1. **Giả định bảo mật:** mô hình BB84 giáo dục và giả định tính toán của ML-KEM, cùng các yêu cầu xác thực, endpoint và quản lý khóa.
2. **Hiệu năng thiết lập khóa:** các đại lượng hiện đo được là runtime simulator BB84 và latency primitive ML-KEM; chúng khác loại và không so sánh trực tiếp được.
3. **Hạ tầng và tính phù hợp:** hiện đánh giá định tính. Chưa có dữ liệu để xếp hạng deployment cụ thể.

## Tiến độ theo workstream

| Workstream | Đã có bằng chứng | Còn mở |
|---|---|---|
| Thành viên 1 — BB84/QKD | Simulator, repeated sweep, xử lý zero-sift, CSV; cohort 140 trial/14 setting đã được tái tính từ raw ngày 08/12 và khớp bảng mean/sample SD. Công thức kỳ vọng được rà theo operation order của mô hình. | CSV không ghi commit/hash producer; kết quả xác nhận tính nhất quán số học/tái tính, không xác nhận provenance code hoặc tính an toàn QKD thực. |
| Thành viên 2 — ML-KEM-768 | Backend `pqcrypto 1.0.0`, API capability và shared-secret round trip được xác minh ngày 08/12. Một benchmark có 50 warm-up và 1.000 mẫu mỗi operation; kết quả được tính lại từ 3.000 latency rows. | Raw run bị Git ignore, chỉ có trong workspace đã đo. Không so sánh trực tiếp với các cohort khác phiên bản/runtime/platform. |
| Thành viên 3 — Phân tích | Plotting, trade-off output, tests và notebook BB84 review nằm trong checkout. Bảng cohort khớp khi làm tròn sáu chữ số. Đã kiểm kê hash/provenance của bốn comparison CSV và bốn PNG tracked. | Artifact lịch sử thiếu raw manifest được giữ nguyên nhưng loại khỏi bằng chứng số liệu hiện hành. Không render notebook vì báo cáo so sánh không phụ thuộc output inline. |
| Thành viên 4 — Threat model | Tài liệu nêu rõ authenticated classical channel cho QKD, ML-KEM không tự xác thực peer, nhãn evidence và giới hạn mô phỏng/benchmark. Codex đã rà công thức và đối chiếu nguồn sơ cấp theo ủy quyền của chủ dự án. | Đây là AI desk review, không phải review của thành viên con người khác; phạm vi không gồm security audit/chứng nhận. |
| Thành viên 5 — Tích hợp | Config, schema, CLI/pipeline và test suite đã có bằng chứng 75 passed, 0 skipped trên môi trường ngày 08/12. Báo cáo so sánh và audit provenance đã liên kết từ README. | Không chạy lại tests trong đợt tài liệu 15/12. Chính sách đã chọn: giữ nguyên artifact tracked và không dùng số liệu thiếu provenance trong kết quả hiện hành. |

### Rà soát nội dung threat model và BB84

Đã rà tài liệu theo nguồn sơ cấp ngày 15/12. Công thức kỳ vọng `e + (1 - 2e) × p/4` phù hợp với thứ tự mô hình đang ghi: intercept-resend, sau đó bit flip độc lập; khi Eve vắng mặt thì QBER kỳ vọng là `e`, còn `p=1, e=0` cho mức 1/4. Công thức sifted fraction `(1-l)/2` cũng phù hợp khi loss Bernoulli độc lập trước phép đo và Alice/Bob chọn basis độc lập đồng xác suất. Các công thức này là kỳ vọng của simulator, không phải security proof hay mô hình detector/channel quang học. Ngưỡng minh họa 0,11 không được diễn giải thành tiêu chí an toàn tổng quát.

NIST FIPS 203 chính thức vẫn ghi planning note ngày 17/11/2025 về issue/errata; cần đối chiếu spreadsheet errata khi trích dẫn chi tiết tiêu chuẩn. NIST SP 800-227 bản cuối được công bố tháng 09/2025 và mô tả khuyến nghị triển khai/sử dụng KEM. Shor–Preskill là nguồn proof cho giao thức BB84 dưới giả định của proof, không chứng nhận simulator của dự án. Nguồn: [NIST FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), [NIST SP 800-227](https://csrc.nist.gov/pubs/sp/800/227/final), [Shor–Preskill, Physical Review Letters](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.85.441).

Chủ dự án xác nhận từ nay tự thực hiện dự án và ủy quyền Codex hoàn thiện các phần còn lại. Theo đó, review này được ghi là AI desk review ngày 15/12, không giả nhận là review của thành viên con người. Công thức, ranh giới claim và nguồn được kiểm tra trong phạm vi bàn giao; đây không phải security audit hoặc chứng nhận.

## Git, PR và artifact

- `feature/qkd` khớp `origin/feature/qkd` tại `1413a62`; `origin/main` ở `1a2869b`.
- GitHub không có PR mở tại thời điểm tra cứu.
- Các nhánh remote `feature/model`, `feature/mlkem-benchmark`, `feature/analysis-plots`, `feature/complete`, `integration/pipeline`, `feature/system-tradeoffs` và `feature/qkd` đều là tổ tiên của checkout hiện tại. `10_11_completing-project` ở `aae3d72` chưa được hợp nhất và dựa trên lịch sử cũ; cần review riêng trước khi dùng.
- Không còn `.pytest-tmp/` được Git theo dõi. Bốn comparison CSV và bốn PNG vẫn tracked; giữ nguyên file. Hash, Git history và khả năng truy xuất nguồn được phân loại trong [audit provenance](ARTIFACT_PROVENANCE_2026-12-15.md); các số legacy thiếu raw/config đầy đủ không dùng cho kết quả chính.
- Không commit hoặc push trong kỳ báo cáo.

## Kết luận trong phạm vi dự án

Dự án hiện hỗ trợ mô tả sự khác biệt về mô hình/giả định và báo cáo một số phép đo cục bộ của simulator/primitive. Dữ liệu chưa đủ để kết luận QKD hoặc PQC nhanh hơn, an toàn hơn trong triển khai, hoặc phù hợp hơn cho một site cụ thể. QKD thực tế cần quantum channel cùng classical channel được xác thực; ML-KEM cần protocol xác thực và quản lý khóa ở tầng ứng dụng. Repository không đo physical secret-key rate, handshake/network, chi phí hay khoảng cách.

## Việc tiếp theo

1. Dùng [báo cáo so sánh QKD/PQC](COMPARISON_QKD_PQC.md) làm phần trả lời trọng tâm; không xếp hạng tốc độ.
2. Artifact legacy thiếu provenance đã được đánh dấu và loại khỏi bằng chứng hiện hành; không cần sửa raw/PNG cũ.
3. Không cần chạy thêm benchmark hoặc render notebook để trả lời câu hỏi nghiên cứu hiện tại; chỉ làm khi mở rộng phạm vi có yêu cầu cụ thể.

Xem [ngữ cảnh dự án](../docs/PROJECT_CONTEXT.md) và [nhật ký tiến độ](../docs/PROGRESS_LOG.md) để biết chi tiết bằng chứng cũ, cấu hình, run ID và giới hạn.
