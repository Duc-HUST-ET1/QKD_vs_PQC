# Nhật ký tiến độ QKD_vs_PQC

## Mốc bổ sung phân tích và slide thuyết trình ngày 30/12/2026

**Trạng thái:** Đã thêm mã đo và vẽ cho phần trình bày, chạy thêm hai phép đo và chỉnh một bản sao của bộ slide. Chưa commit hoặc push. So với mốc 17/12, mốc này có thêm thí nghiệm quét đồng thời Eve và nhiễu và một lượt benchmark ML-KEM thứ hai; số liệu của báo cáo cuối kỳ giữ nguyên.

| Hạng mục | Bằng chứng |
|---|---|
| Mã mới | `src/qkd_pqc/qkd/joint_sweep.py`, `src/qkd_pqc/analysis/slide_figures.py`, `scripts/run_slide_analysis.py`, `tests/test_slide_analysis.py`. Không đổi schema CSV hoặc config dùng chung. |
| Kiểm thử | CPython 3.12.16, Linux 6.8.0-163-generic x86_64. `python -m pytest -q -p no:cacheprovider`: 75 passed trước thay đổi, **82 passed, 0 skipped** sau thay đổi. |
| Quét Eve × nhiễu | p ∈ {0; 0,25; 0,5; 0,75; 1}, e ∈ {0; 0,05; 0,1}, loss 0, 10 trial/setting, 100.000 tín hiệu/trial, seed từ 1042; 150 CSV, chạy ngày 29/12 (UTC). QBER trung bình: e=0,1 và p=0 là 10,012%; e=0,05 và p=0,25 là 10,673%. |
| ML-KEM lượt hai | Run `mlkem_20261229T175123_0c73abf9`, 50 warm-up, 1.000 mẫu/thao tác, `pqcrypto 1.0.0`, cùng CPU i5-1135G7, kernel 6.8.0-163 (lượt 17/12 dùng 7.2.5). Median/p95 (µs): keygen 63,295/83,654; encaps 75,582/103,418; decaps 92,634/123,656. Thứ tự ba thao tác giữ nguyên; median cao hơn lượt 17/12 khoảng 5–6%, p95 cao hơn 23–28%. Chưa tách được nguyên nhân. |
| Tái lập | Chạy lại toàn bộ sweep mặc định vào thư mục tạm cho mean QBER trùng với cohort 17/12 ở mọi setting. Gói 17/12 còn khớp `SHA256SUMS`. |
| Đầu ra local | `reports/generated/slides-2026-12-30/` (Git ignore): raw của hai phép đo mới, `summary.json` kèm SHA-256 của đầu vào và hình. Số liệu BB84 một trục và ML-KEM lượt một trên slide lấy từ gói 17/12. |
| Slide | Bản sao đã chỉnh có 28 slide chính và 2 slide dự phòng (phần cơ chế hai giao thức, cơ chế bảo mật và thuật toán trong mã nguồn được vẽ thành lưu đồ), ghi chú người nói khớp `Noi_dung_thuyet_trinh_Nhom_12.md`. File gốc không đổi. Hai file `.pptx` chứa mã sinh viên nên không đưa vào Git. Đã kiểm tra cấu trúc file và xem bản render bằng LibreOffice; chưa mở bằng Microsoft PowerPoint. |

Lệnh tạo lại hình:

```bash
python scripts/run_slide_analysis.py --output reports/generated/slides-2026-12-30 \
  --baseline-raw reports/generated/verification-2026-12-17/raw \
  --repeat-raw reports/generated/slides-2026-12-30/raw/repeat \
  --figures figures/slides
```

PNG nằm ở `figures/slides/` (Git ignore). Mỗi slide đồ thị có link tương đối tới đúng file, nên bản `.pptx` cần đặt ở thư mục gốc repo thì link mới mở được.

**Đường cận khóa bí mật:** slide có thêm hình `bb84_secret_fraction.png` tính `r = 1 − 2h(Q)` (Shor–Preskill, tiệm cận, đơn photon lý tưởng) tại QBER đo được: p = 0,1 cho r ≈ 0,66; p = 0,25 cho r ≈ 0,33; p = 0,5 cho r = 0. Đây là tính lý thuyết; mô phỏng không thực hiện hòa giải lỗi hoặc khuếch đại riêng tư. Lưu đồ KeyGen/Encaps/Decaps trên slide tóm lược FIPS 203, không phải mã của dự án.

**Giới hạn:** Các mốc vượt ngưỡng 11% (p ≈ 44%, 27%, 5% với e = 0; 0,05; 0,1) tính từ công thức kỳ vọng `e + (1−2e)p/4`, ngưỡng chỉ mang tính minh họa. Phần động cơ (thuật toán Shor) và ML-DSA/FIPS 204 trên slide không có trong báo cáo cuối kỳ. **Việc tiếp theo:** nhóm duyệt slide, tập trình bày và quyết định có commit mã mới hay không.

## Mốc chốt kỹ thuật ngày 17/12/2026

**Trạng thái:** Hoàn thành kiểm thử, tái lập thí nghiệm và đóng gói bằng chứng trong phạm vi đề tài. Bước tiếp theo là viết báo cáo cuối kỳ. So với ngày 15/12, mốc này bổ sung dữ liệu gốc, hình và kết quả kiểm thử của checkout hiện tại, đồng thời sửa tiêu đề hình BB84 bị cắt khi xuất PNG.

| Hạng mục | Bằng chứng đã đối chiếu |
|---|---|
| Git và PR | Worktree bắt đầu sạch ở `feature/qkd` @ `37147602d0bb1764166be910a29550f40b09c3c5`, khớp `main` và các ref remote-tracking tương ứng. [PR #13](https://github.com/Duc-HUST-ET1/QKD_vs_PQC/pull/13) đã merge ngày 15/12. GitHub trả 0 PR mở. Đã rà commit `aae3d72` của nhánh cũ `10_11_completing-project`. Phân nhóm theo runtime và khử trùng mẫu đã có trong `HEAD`. Đề xuất xóa hình cũ và cách xử lý CSV thiếu metadata của nhánh cũ không cần cho lượt chạy cô lập dùng metadata đầy đủ. Không commit, push hoặc nhập nhánh. |
| Môi trường và kiểm thử | CPython 3.12.16, Ubuntu 22.04.5 LTS x86_64/glibc 2.35, Intel Core i5-1135G7, `pqcrypto 1.0.0`, PyYAML 6.0.5, Matplotlib 3.11.2 và pytest 9.2.0. `python -m pytest -q -p no:cacheprovider` đạt **75 passed, 0 skipped**, lần đầu 6,28 giây và lần cuối sau sửa tiêu đề 5,63 giây. Capability check và kiểm tra shared-secret round trip đạt. |
| Pipeline tích hợp | `python scripts/run_all.py --sweep --config reports/generated/verification-2026-12-17/experiment_config.yaml` hoàn tất cả bốn bước. Config giữ nguyên tham số thí nghiệm mặc định và chuyển cả ba đường dẫn đầu ra vào thư mục riêng. Analysis dùng đúng 140 CSV sweep và 1 CSV ML-KEM. Run BB84 đơn nằm ngoài sweep. Pipeline sinh 5 PNG và bảng `comparison_20261217T153025_93269d15.csv`. |
| BB84 | 140 trial thuộc 14 setting × 10, 100.000 tín hiệu/trial, lịch seed tính từ seed khởi đầu 42. Đối chiếu run ID, seed/cấu hình, số gửi/nhận/mất, số sifted/lỗi, các tỷ lệ và thời gian vòng lặp. Cả 37 giá trị tổng hợp trong bảng Eve/noise/loss ngày 19/10 khớp sau khi làm tròn 6 chữ số thập phân. Đây là lần tái lập ngày 17/12 với CSV và run ID mới. Kho hiện tại thiếu raw của đợt 19/10. |
| ML-KEM-768 | Run `mlkem_20261217T153024_62ab05bc` có 50 warm-up và 3.000 mẫu latency, 1.000 mẫu mỗi thao tác. Đọc lại từng mẫu xác nhận median/p95 nearest-rank (µs): key generation 59,866/67,998, encapsulation 71,842/80,529, decapsulation 87,777/98,252. Thống kê khớp cả raw và bảng comparison. Run Windows ngày 08/12 được ghi riêng do khác môi trường. |
| Hình và provenance | Đã ngắt thông tin mean ± 1 SD và cỡ mẫu sang dòng riêng để tiêu đề BB84 hiển thị đủ. Vẽ lại từ đúng CSV của pipeline và xác nhận bảng comparison tái sinh khớp từng byte với bảng đã lưu. Gói local `reports/generated/verification-2026-12-17.zip` chứa raw, hình, bảng, config, phiên bản dependency, bản vá tạo hình, mã đối chiếu, log đã lược bỏ đường dẫn cá nhân và manifest SHA-256. Bốn CSV comparison và bốn PNG lịch sử vẫn nguyên trạng. Hash của bốn PNG khớp kiểm kê 15/12 và bốn CSV khớp Git blob. Hash CSV trong kiểm kê khớp với cùng dữ liệu khi biểu diễn xuống dòng CRLF. |

**Giới hạn dùng cho báo cáo:** QBER và sifted fraction mô tả mô phỏng bit/basis cổ điển. Thời gian BB84 đo vòng lặp Python. Latency ML-KEM đo ba thao tác cục bộ, theo từng môi trường. Dữ liệu dự án chưa bao gồm handshake mạng, secret-key rate trên phần cứng, hoặc phép đo chi phí, khoảng cách và hiệu quả triển khai tại một địa điểm cụ thể. Phân tích định tính về bảo mật, xác thực và hạ tầng nằm trong [báo cáo so sánh](../reports/COMPARISON_QKD_PQC.md) và [mô hình đe dọa](THREAT_MODEL.md).

## Mốc tuần 09–15/12/2026

**Báo cáo tuần 09–15/12:** [báo cáo tiến độ tuần](../reports/PROGRESS_REPORT_2026-12-15.md). Trong kỳ xác nhận hoạt động rà soát tài liệu và provenance vào 15/12; benchmark/test gần nhất vẫn là bằng chứng ngày 08/12, không chạy mới trong kỳ.

**Đã đối chiếu câu hỏi nghiên cứu với README, cập nhật trạng thái Git/PR và rà theo năm workstream.** Câu hỏi dự án vẫn có ba phần: khác biệt giả định bảo mật; hiệu năng thiết lập khóa có thể đo; và ảnh hưởng của yêu cầu hạ tầng đến mức phù hợp triển khai. Không có dữ liệu mới về benchmark hay raw CSV trong lần cập nhật tài liệu này.

### Bằng chứng và trạng thái hiện tại

| Hạng mục | Trạng thái ngày 15/12 | Giới hạn / việc tiếp theo |
|---|---|---|
| README và câu hỏi nghiên cứu | README diễn đạt một câu hỏi tổng hợp, được phân rã thành ba trục: security assumptions, measurable key-establishment performance, deployment infrastructure/suitability. Phạm vi hiện tại trả lời bằng threat model định tính, mô phỏng BB84 cổ điển, latency primitive ML-KEM và phân tích trade-off. | Không có phép đo chung để xếp hạng QKD/PQC; không có handshake mạng, physical key rate hay đánh giá site/cost/distance. |
| Git và PR | Checkout `feature/qkd` = `origin/feature/qkd` tại `1413a62ac644cf9776942b3516054cb41d613f29`; `origin/main` tại `1a2869b`. Worktree ban đầu có các thay đổi tài liệu chưa commit từ lượt rà soát trước trong cùng phiên; không có thay đổi code/data. GitHub PR search trả về 0 PR mở. Các remote feature branches của workstream đều ancestry của checkout hiện tại. | `origin/10_11_completing-project` tại `aae3d72` chưa được hợp nhất và nằm trên lịch sử cũ; không cherry-pick/merge khi chưa review diff. Không commit/push trong lần này. |
| Artifact tracked | `git ls-files` cho thấy không còn `.pytest-tmp/`; còn bốn comparison CSV và bốn PNG tracked. Đã tạo kiểm kê SHA-256, Git history và tình trạng raw source. | Chính sách theo chỉ đạo chủ dự án: giữ nguyên artifact; không dùng historical metrics thiếu raw/config đầy đủ trong kết quả hiện hành. Các file mới cần manifest provenance. |
| BB84 / Thành viên 1 | Code, sweep, zero-sift handling, schema, tests và tài liệu đã có; cohort 140 CSV và các bảng được tái tính, đối chiếu ngày 08/12. AI desk review 15/12 kiểm tra công thức theo operation order và ranh giới claim. | CSV không lưu hash producer; review là review tài liệu do Codex thực hiện theo yêu cầu chủ dự án, không phải human peer review/security audit. Không cần thêm peer review để trả lời phạm vi hiện tại. |
| ML-KEM / Thành viên 2 | Ngày 08/12 xác minh `pqcrypto 1.0.0`, capability check, shared-secret round trip và benchmark 50 warm-up × 1.000 mẫu/thao tác; suite khi đó 75 passed, 0 skipped. | Raw run bị ignore và local; không so sánh hiệu năng với cohort khác backend/runtime/platform. |
| Analysis / Thành viên 3 | Code/test phân tích và notebook đối chiếu cohort có trong HEAD; số tổng hợp BB84 khớp đến 6 chữ số thập phân. Kiểm kê provenance đã phân loại cả 4 CSV và 4 PNG tracked; historical metrics thiếu raw được loại khỏi so sánh chính. | Không render notebook vì báo cáo so sánh không cần output inline; chỉ thực hiện nếu cần phát hành notebook có chart hiển thị sẵn. |
| Threat model / Thành viên 4 | Threat model và references phân biệt mô hình giáo dục, giả định tính toán, authenticated classical channel, authentication peer, evidence labels và giới hạn. Desk review ngày 15/12 đối chiếu công thức và kiểm tra FIPS 203, SP 800-227, Shor–Preskill ở nguồn sơ cấp. | Phạm vi desk review không bao gồm kiểm toán an ninh; FIPS errata cần kiểm tra trước khi trích thông số chi tiết của tiêu chuẩn. |
| Integration / Thành viên 5 | Config, CSV interfaces, CLI status, pipeline và tests đã có bằng chứng 75 passed, 0 skipped tại 08/12; docs được cập nhật đến HEAD 08/12. README liên kết báo cáo so sánh và audit provenance. | Không chạy lại test trong đợt rà soát tài liệu này. Không có integration blocker mở cho phạm vi so sánh hiện tại. |

### Trạng thái câu hỏi nghiên cứu

| Trục | Kết luận được hỗ trợ hiện tại | Chưa trả lời |
|---|---|---|
| Giả định bảo mật | BB84 mô hình hóa bit/basis, intercept-resend, bit flip và loss; ML-KEM dựa trên giả định tính toán module-lattice. Cả hai đều cần controls/protocol ở ngoài primitive để xác thực danh tính và bảo vệ endpoint. | Không phải security proof/audit; không có kiểm thử tấn công implementation, endpoint hoặc tích hợp ứng dụng. |
| Hiệu năng thiết lập khóa | Có runtime simulator và latency riêng cho keygen/encapsulation/decapsulation ở các môi trường được ghi rõ. | Chưa đo cùng đại lượng end-to-end, handshake, mạng, physical secret-key rate hay phép so sánh công bằng chung. |
| Hạ tầng / suitability | Threat model mô tả yêu cầu định tính: QKD cần quantum channel và authenticated classical channel; ML-KEM chạy trên hạ tầng tính toán cổ điển nhưng vẫn cần protocol authentication và key management. | Không có số liệu site, cost, distance, throughput thực tế, vận hành hay tiêu chí quyết định cho deployment cụ thể. |

**Thay đổi so với mốc 08/12:** chỉ bổ sung bản bàn giao hiện hành và rà tình trạng Git/PR/nhánh cùng danh sách artifact được theo dõi. Không thay đổi code, schema, config, dữ liệu hoặc kết quả thí nghiệm. `git diff --check` được dùng để kiểm tra tài liệu; không chạy tests/benchmark trong đợt này.

**Trạng thái hoàn tất phạm vi hiện tại:** đã soạn báo cáo so sánh QKD/PQC, hoàn thành AI desk review theo ủy quyền của chủ dự án, và kiểm kê/hash/phân loại artifact lịch sử. Không có việc bắt buộc còn mở để trả lời câu hỏi nghiên cứu hiện hành. Benchmark cùng môi trường, render notebook và review con người là lựa chọn chỉ khi có yêu cầu mở rộng sau này.

## Mốc rà soát ngày 08/12/2026

**Đã tái kiểm tra cohort BB84 140 trial và chạy benchmark ML-KEM thật trên backend `pqcrypto 1.0.0`.** CSV BB84 hiện có được đọc chỉ-đọc; một raw CSV ML-KEM mới được sinh theo cấu hình mặc định và kiểm tra lại thống kê. Việc này hoàn thành đối chiếu số liệu cho hai workstream trong môi trường hiện tại, nhưng không thay thế review học thuật độc lập hoặc benchmark so sánh phiên bản có kiểm soát.

### Thay đổi và bằng chứng so với mốc 27/11

| Hạng mục | Kết quả xác minh | Giới hạn |
|---|---|---|
| Cohort BB84 | Đọc `data/raw/qkd_20261019T1509*.csv`: 140 file, 140 dòng, 1 dòng/file, một schema, 14 setting × 10 trial. Có 140 run ID và seed duy nhất, không trùng `(seed, configuration)`, không thiếu trường bắt buộc và không lỗi các bất biến `received + lost = n_signals`, `error_bits ≤ sifted_bits ≤ received_signals`, QBER/sifted fraction. | CSV không gắn mã commit/hash của producer; tái tính xác nhận số liệu chứ không xác nhận provenance của mã đã tạo chúng. |
| Đối chiếu kết quả | Mean QBER của sáu setting Eve và năm setting noise khớp bảng trong [báo cáo BB84](../reports/QKD_BB84_EXPERIMENT.md) khi làm tròn 6 chữ số. Với loss 0/0,1/0,3/0,5/0,8, mean sifted fraction là 0,499788/0,449430/0,349431/0,249090/0,099929; mean received fraction tương ứng là 1,000000/0,899831/0,699848/0,499447/0,199682. | Mỗi setting chỉ có 10 trial; đây là mô phỏng bit/basis cổ điển, không phải số đo phần cứng QKD hay bằng chứng an toàn. |
| Notebook đối chiếu | Tạo [bb84_cohort_review.ipynb](../reports/bb84_cohort_review.ipynb) với kiểm tra dữ liệu, tổng hợp mean ± sample SD và biểu đồ observed-vs-expectation. Ba code cell đã chạy qua `.venv` Python 3.14.2; kiểm tra khẳng định 140 row, 14 setting, 0 lỗi integrity. | Notebook tool trong phiên không render output cell; người mở notebook cần chạy để thấy inline chart/output. Không sửa raw BB84/PNG; benchmark ML-KEM tạo riêng một CSV raw mới. |
| ML-KEM backend và benchmark | Extra `.[mlkem]` cài `pqcrypto 1.0.0`; module `pqcrypto.kem.ml_kem_768` có `keygen/encaps/decaps`, capability check/shared-secret round trip đạt. Run `mlkem_20261208T144927_f18a565f`: 50 warm-up, 1.000 mẫu cho mỗi thao tác, 3.000 rows, Python 3.14.2, `Windows-10-10.0.19043-SP0`. Median/p95 nearest-rank (µs): keygen 55,2/66,9; encaps 66,7/82,1; decaps 85,9/102,3. Tính lại từ `latency_us` khớp số trong CSV; kích thước khớp 1.184/2.400/1.088/32 byte. | Raw CSV bị ignore và chỉ có trong workspace. Không so sánh trực tiếp với lịch sử `pqcrypto 0.4.0`/Python 3.13.14/Windows build 26200; backend/runtime/platform khác nhau, không thể quy chênh lệch latency cho một thay đổi duy nhất. Đây là primitive timing, không phải handshake. |
| Kiểm thử | `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider`: **75 passed, 0 skipped** trong 6,85 giây sau khi cài optional extra. | Kết quả chỉ xác nhận test trên checkout/môi trường này; không phải security audit. |
| GitHub/Git | `feature/qkd` và `origin/feature/qkd` ở `5e54b6f`; `origin/main` ở `1a2869b` (PR #11). Không có PR mở khi kiểm tra; worktree sạch trước khi bắt đầu và không commit/push trong phiên. | Nhánh `10_11_completing-project` (`aae3d72`) dựa trên mốc cũ `024669e`, cần review/chọn lọc nếu muốn dùng; không tự nhập nhánh. |

### Việc tiếp theo

1. Nhờ reviewer khác kiểm tra mô hình BB84, công thức kỳ vọng, nguồn tham khảo và giới hạn claim; đánh dấu đây là review khoa học riêng, không gộp với việc tái tính CSV.
2. Nếu cần so sánh ML-KEM giữa phiên bản, thiết kế phép đo cùng runtime/platform, lặp độc lập và lưu mỗi raw run; không kết luận benchmark 08/12 nhanh hơn các phép đo lịch sử khác môi trường.
3. Gắn provenance nguồn/config/code với từng bảng và hình cũ, hoặc giữ rõ trạng thái chưa xác minh; chốt chính sách artifact với nhóm.
4. Chạy notebook trong VS Code để lưu/hiển thị kết quả trực quan nếu cần phát hành báo cáo có hình.

## Tuần 11 · cập nhật đến 27/11/2026

**Từ mốc 24/11, nhóm đã lưu các sửa đổi phân tích của tuần 10 trên nhánh riêng, gỡ fixture pytest khỏi Git trên nhánh trade-offs và có thêm một raw CSV BB84 ngày 27/11.** Việc đối chiếu tuần này xác nhận các số latency ML-KEM từ ba CSV tháng 10 và đầu tháng 11. Chưa có raw của một benchmark ML-KEM mới trong kỳ 25–27/11. Các số liệu và run ID đầy đủ nằm trong [ngữ cảnh dự án](PROJECT_CONTEXT.md).

### Mốc đối chiếu ngày 24/11

Nguồn chính là bản PDF *Nhóm 12_Tuần 10_Báo cáo.docx.pdf* do nhóm cung cấp, kỳ 17–24/11, mục 1, 3, 5 và 7. Bản này mô tả checkout `feature/qkd` tại `c8166f7`, cùng commit với main khi đó. PR #10 đã merge. Tại thời điểm viết, nhóm báo cáo đã sửa cách đếm timing BB84 theo run ID, khử trùng mẫu ML-KEM theo bộ ba (run ID, thao tác, iteration), tách cohort runtime và đổi nhãn số đo BB84. Các thay đổi lúc ấy chưa commit. Nhóm báo cáo **73 passed, 2 skipped** trên Windows, Python 3.14.2, thiếu pqcrypto và thiếu raw ML-KEM tại máy lập báo cáo. [Bản Markdown trên nhánh của nhóm](https://github.com/Duc-HUST-ET1/QKD_vs_PQC/blob/146687f/reports/PROGRESS_REPORT_2026-11-24.md)

### Những thay đổi có bằng chứng sau mốc báo cáo

| Mốc | Đã xác minh | Ý nghĩa cho tuần 11 |
|---|---|---|
| 24/11, sau khi lập báo cáo | GitHub ghi commit `146687f` trên `feature/qkd` lúc 14:51 UTC. Diff với main có mã phân tích, nhãn trade-off, ba test hồi quy mô tả trong PDF, tài liệu và báo cáo 24/11. | Công việc tuần 10 đã có commit để review. Ngày 27/11 nhánh này đi trước main một commit. Chưa có bằng chứng đã tích hợp các sửa đó vào main hoặc checkout dùng để kiểm tra tuần 11. |
| 27/11, Git | `66e687c` gỡ 21 đường dẫn fixture khỏi Git trên `feature/system-tradeoffs`. `git ls-files -- .pytest-tmp` rỗng trên nhánh này. | Đã xử lý phần fixture trên một nhánh. PR #10 chỉ merge đến head `0b2eff5`. Quyết định chung về các PNG và CSV được theo dõi vẫn mở. |
| 27/11, BB84 | Raw `qkd_20261127T150032_8e76e66e.csv` cho 484/49.990 bit lỗi sau sifting, QBER ≈ 0,9682%. Cấu hình và số đếm trùng raw ngày 17/11. Vòng lặp mới mất 220.778,3 µs cho 100.000 tín hiệu. | Có thêm một quan sát timing trên máy chạy. Cùng seed/cấu hình chỉ đóng góp một kết quả QBER xác định. Hai lần timing chưa đủ để kết luận có cải thiện hiệu năng. |
| 27/11, bảng tổng hợp | SHA-256 của hai file `data/processed/comparison_20261117T153823_a1175778.csv` và `comparison_20261127T150039_832243fe.csv` trùng nhau. Bảng ghi 7 dòng QKD sau khử trùng, 7 setting theo mã hiện tại và 1 dòng timing, 520.126,1 µs của ngày 17/11. | `run_analysis.py` sắp xếp đường dẫn, `_unique_qkd_runs` giữ dòng đầu theo seed/cấu hình trước khi tính timing. Điều này giải thích vì sao bảng ngày 27/11 thiếu timing mới dù raw còn nguyên. Các CSV cũ thiếu trường loss, nên cần xét cả schema khi diễn giải số setting. |
| 27/11, ML-KEM | Tính lại median và p95 từ 9.000 dòng raw. Mỗi thao tác có 3.000 mẫu gộp thuộc ba run cùng metadata đã ghi. Median/p95 gộp (µs) lần lượt là 588,90/3.732,8 cho keygen, 584,55/2.883,8 cho encaps, 163,15/514,9 cho decaps. | Khớp bảng mới. Các số riêng trong bảng 25/10 cũng khớp raw 19/10. Việc khớp số chỉ xác nhận phần thống kê ML-KEM. Giá trị `mean_qber` gộp 6 cấu hình trong bảng 25/10 không phù hợp để báo cáo cho một cấu hình. |
| 27/11, kiểm thử | Chạy suite tại `66e687c` bằng Python 3.13.14, đạt **70 passed, 2 skipped**. Hai test ML-KEM thật bị skip. Module pqcrypto 0.4.0 cài tại đây có API khác các callable adapter yêu cầu. | Suite lịch sử 73/2 và suite 70/2 ứng với hai cây mã và môi trường khác nhau. Ba test hồi quy của `146687f` vắng trên nhánh này. Chưa xác minh chạy backend thật trên HEAD hiện hành. |
| 27/11, bàn giao | Bổ sung `AGENTS.md`, bản ngữ cảnh hiện hành và nhật ký theo mốc có đường dẫn nguồn. | Phiên sau có thể tra cứu quy tắc, kiểm thử, dữ liệu và việc mở ngay trong repository khi các tài liệu được chia sẻ. |

**Phạm vi của bằng chứng.** Raw và các bảng tháng 11 có mặt tại workspace rà soát, mặc định bị Git bỏ qua. Tệp CDF đã có thay đổi cục bộ trước đợt bàn giao. Chưa có manifest ánh xạ từng PNG đến danh sách CSV, cấu hình và phiên bản mã đã dùng để vẽ. Các nhận định định tính về hạ tầng và xác thực được giữ riêng với kết quả đo. [Mã phân tích ở checkout](../src/qkd_pqc/analysis/plotting.py) · [PR #10](https://github.com/Duc-HUST-ET1/QKD_vs_PQC/pull/10)

### Việc tiếp theo từ danh sách tuần 10

Các vai trò dưới đây theo [phân công repository](TEAM_ASSIGNMENTS.md). Việc phê duyệt tích hợp và chính sách dữ liệu thuộc về nhóm.

| Việc còn mở | Vai trò phối hợp | Dấu hiệu hoàn tất |
|---|---|---|
| Review thay đổi phân tích trên `146687f` và fixture trên `66e687c` | TV3, TV4, TV5 | Có quyết định cho từng nhánh và bằng chứng test trên commit đích. Phép thử hai timing khác run ID/cùng seed giữ đủ timing và chỉ đếm một kết quả QBER. |
| Xác minh backend ML-KEM với mã cần công bố | TV2, TV5 | Capability check và test round trip/export thực sự chạy. Nếu nhóm thực hiện benchmark mới, lưu run ID, metadata và CSV theo từng thao tác. |
| Hoàn thiện provenance của bảng và hình, thống nhất artifact chia sẻ | TV2, TV3, TV5 | Mỗi artifact công bố truy được đúng tập raw, cấu hình, phiên bản mã và lệnh phân tích. Clone mới truy cập được bằng chứng đã duyệt. |
| Review độc lập BB84 và claim bảo mật | TV1, TV4 và reviewer khác người lập | Có ghi nhận kiểm tra cohort 140 trial, công thức, nguồn và giới hạn bằng văn bản. |
| Chốt phạm vi kết luận hệ thống | TV4, TV5 | Báo cáo giới hạn số đo ở simulator/primitive. Kết luận về handshake, site, cự ly hoặc chi phí chỉ bổ sung khi có thiết kế đo và dữ liệu phù hợp. |
