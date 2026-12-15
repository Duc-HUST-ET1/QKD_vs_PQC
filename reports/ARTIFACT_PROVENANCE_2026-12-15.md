# Kiểm kê provenance artifact được Git theo dõi

**Ngày kiểm kê:** 15/12/2026
**Checkout:** `feature/qkd` @ `1413a62ac644cf9776942b3516054cb41d613f29`
**Phạm vi:** bốn comparison CSV và bốn PNG nằm trong Git. SHA-256 dưới đây tính trên file trong checkout. Raw data được giữ nguyên.

## Comparison CSV

| Artifact | Git provenance | SHA-256 | Nội dung/nguồn | Cách xử lý trong báo cáo hiện hành |
|---|---|---|---|---|
| `comparison_20261018T181030_f6beaa6c.csv` | Thêm tại `45f564c` (19/10/2026). | `937C75D5EC60871807A4B71FA194124A93184D271799637EE17506098345D637` | Một hàng QKD ghi QBER 0,00884671, sifted fraction 0,49736, `valid_run_rows=1`. Hai raw BB84 ngày 18/10 hiện có cùng seed/config và cùng các giá trị này; bảng không ghi file nguồn nên không thể xác định chính xác file nào đã được dùng. | Số liệu lịch sử; không dùng làm kết quả cohort chính. Có thể truy khớp giá trị với raw local, nhưng thiếu manifest input. |
| `comparison_20261018T181620_f17081ee.csv` | Thêm tại `45f564c` (19/10/2026). | `6280284DB370AEB73E83EB0FC866457B2D9F2C1009E8DF158F4A1C943DA05EF1` | Ghi QBER mean 0,08980496 và sifted fraction 0,49765167 qua 6 run/config khác nhau. Báo cáo lịch sử đã ghi nhận đây là mean gộp nhiều setting; QBER phụ thuộc setting nên không tương đương mean lặp của một setting. | Không dùng các hàng measured trong so sánh hiện hành; giữ file nguyên trạng làm lịch sử. |
| `comparison_20261019T085604_0a1ec043.csv` | Thêm tại `82a59dd` (19/10/2026). | `6474F5F75A49762CA03371C71151177ABB88A2A88CC095F13656DC775D4ECF58` | Chứa cùng QKD aggregate 6 run ở trên và ML-KEM median/p95 lịch sử. Không có raw ML-KEM tương ứng trong workspace hiện tại; raw duy nhất đang có là run ngày 08/12/2026 với backend/runtime/platform khác. | Không dùng các hàng measured cũ trong kết quả hiện hành. Nhận định định tính vẫn được trình bày trong báo cáo so sánh mới với nguồn tham khảo. |
| `comparison_20261025T022915_ef778c5c.csv` | Thêm/cập nhật tại `82a59dd` và `be9369b`. | `6474F5F75A49762CA03371C71151177ABB88A2A88CC095F13656DC775D4ECF58` | SHA-256 và Git blob SHA trùng chính xác với file ngày 19/10 (`764fc83a738963519faea79cbd42c6c770907515`): hai file byte-for-byte giống nhau dù tên/run timestamp khác. | Xem như bản sao lịch sử; không tính thành nguồn quan sát độc lập. |

## Hình PNG

| Artifact | Git provenance | SHA-256 | Trạng thái nguồn | Cách xử lý |
|---|---|---|---|---|
| `qber_vs_channel_error_rate.png` | Thêm tại `45f564c`; không có manifest input gắn cùng commit. | `BF1D76960C85CFB99337F10BE2192AA60B8F0BF790122A0D3FAB6AA18343799A` | Có cohort BB84 raw hiện tại trong workspace, nhưng không có manifest khẳng định chính xác file/config/code đã vẽ PNG này. | Không dùng PNG này làm bằng chứng số liệu mới; dùng bảng/notebook gắn cohort 140 raw trong báo cáo BB84. |
| `qber_vs_eve_probability.png` | Thêm tại `45f564c`; không có manifest input gắn cùng commit. | `91782DA33C39293BC2DC7BEEE5A24E31AB1E991025667DBEB30EFE775E7672B9` | Cùng giới hạn provenance với các hình QKD khác. | Không dùng làm bằng chứng chính; không xóa/thay file. |
| `sifted_fraction_vs_channel_error_rate.png` | Thêm tại `45f564c`; không có manifest input gắn cùng commit. | `003C6163E6199E6017FA4F4C0CEEB0325BCD45C6DF9C6A576ED5BD737AC412FA` | Cùng giới hạn provenance với các hình QKD khác. | Không dùng làm bằng chứng chính; không xóa/thay file. |
| `mlkem_latency_cdf.png` | Thêm tại `82a59dd`, cập nhật tại `2fe8506`; không có raw input manifest gắn hình. | `36443019B1E8E4AE4E851C4D48B007CEB1DD49E5519142BBE7A5E22A9B8B64E5` | Raw ML-KEM lịch sử dùng cho CDF không có trong workspace hiện tại; CSV summary lịch sử cũng không thay thế raw latency distribution. | Không diễn giải phân phối từ hình này như kết quả được tái xác minh; giữ file nguyên trạng. |

## Nguồn dữ liệu hiện có và quy ước sử dụng

- Workspace có 140 raw CSV của cohort BB84 `qkd_20261019T1509*.csv`, tổng cộng 145 raw BB84 CSV và một raw ML-KEM CSV. Các raw CSV bị Git ignore; không đưa raw hoặc bí mật vào manifest.
- Cohort 140 BB84 đã được đối chiếu tại [báo cáo thí nghiệm](QKD_BB84_EXPERIMENT.md). ML-KEM run `mlkem_20261208T144927_f18a565f` có thống kê và môi trường trong [báo cáo 08/12](PROGRESS_REPORT_2026-12-08.md); raw tại workspace hiện tại, không được commit.
- Báo cáo [so sánh QKD/PQC](COMPARISON_QKD_PQC.md) chỉ dùng bằng chứng BB84 đã đối chiếu và run ML-KEM 08/12 theo đúng phạm vi/tầng đo; không dùng các metric historical chưa truy raw đầy đủ để lập kết luận.
- Các artifact tracked được giữ nguyên. Quyết định sử dụng chúng làm lịch sử nhưng loại số liệu thiếu provenance khỏi kết quả hiện hành được ghi nhận theo yêu cầu chủ dự án ngày 15/12/2026. Từ nay, hình/bảng mới dùng trong báo cáo cần manifest gồm file raw/run IDs, config, commit producer, lệnh phân tích và hash output.

Các hash trên hỗ trợ phát hiện thay đổi file, không tự xác nhận nguồn raw hoặc tính đúng của phép phân tích.
