# Báo cáo

Đặt tại đây các tài liệu báo cáo đã được nhóm rà soát. CSV raw, bảng dẫn xuất và hình được tạo
tự động vẫn thuộc `data/raw/`, `data/processed/` và `figures/`; không commit output tự sinh chưa
được kiểm tra.

## Báo cáo QKD

[Báo cáo thí nghiệm BB84](QKD_BB84_EXPERIMENT.md) ghi phương pháp, cấu hình, thống kê quan sát và
trạng thái kiểm thử của batch sinh ngày 2026-10-19. Bản này được tái tính từ output thực và có AI
desk review ngày 15/12/2026 theo ủy quyền của chủ dự án; phần review này
không phải human peer review hay security audit.

## Báo cáo tích hợp

[Báo cáo tích hợp và tái lập](INTEGRATION_REPORT.md) ghi môi trường, kết quả `pytest`/pipeline,
benchmark ML-KEM-768 đầu tiên có CSV raw, các vấn đề phát hiện và thứ tự merge đề xuất (2026-10-27).

## Báo cáo tiến độ

[Mốc chốt kỹ thuật ngày 17/12/2026](../docs/PROGRESS_LOG.md#mốc-chốt-kỹ-thuật-ngày-17122026) ghi kết quả kiểm thử và lần tái lập đầy đủ trên Linux. Gói bằng chứng local `reports/generated/verification-2026-12-17.zip` có CSV gốc, hình và manifest truy xuất nguồn để viết báo cáo cuối kỳ.

[Báo cáo tiến độ tuần 17–24/11/2026](PROGRESS_REPORT_2026-11-24.md) tổng hợp thay đổi,
kiểm thử, mức độ đáp ứng câu hỏi nghiên cứu và các việc còn mở tại commit `c8166f7`.

[Báo cáo tiến độ ngày 08/12/2026](PROGRESS_REPORT_2026-12-08.md) cập nhật đối chiếu cohort BB84,
benchmark ML-KEM-768 mới, kiểm thử và các giới hạn/việc còn mở tại checkout `5e54b6f`.

[Báo cáo tiến độ tuần 09–15/12/2026](PROGRESS_REPORT_2026-12-15.md) ghi hoạt động xác nhận trong kỳ, tình trạng hiện tại và
phạm vi AI desk review được chủ dự án yêu cầu.

[Báo cáo so sánh QKD/PQC](COMPARISON_QKD_PQC.md) trả lời ba trục nghiên cứu, không xếp hạng
nhanh/chậm. [Kiểm kê provenance artifact](ARTIFACT_PROVENANCE_2026-12-15.md) phân loại các
comparison CSV/PNG lịch sử được Git theo dõi và giới hạn nguồn của chúng.
