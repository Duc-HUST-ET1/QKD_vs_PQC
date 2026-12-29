# Nội dung thuyết trình Nhóm 12

**Đề tài:** Quantum Key Distribution versus Post-Quantum Cryptography: Security Models and System Trade-offs

Đi cùng file `Lý thuyết mật mã - Nhóm 12 - bản chỉnh sửa.pptx`. Nội dung dưới đây trùng với ghi chú người nói trong slide.
Slide 29–30 là slide dự phòng, không trình bày.

---

## Slide 1. Trang bìa

Kính chào thầy cô và các bạn. Em xin đại diện Nhóm 12 trình bày đề tài: phân phối khóa lượng tử so với mật mã hậu lượng tử, xét về mô hình bảo mật và đánh đổi hệ thống.

Nhóm chọn BB84 làm đại diện cho phân phối khóa lượng tử, gọi tắt là QKD, và ML-KEM-768 làm đại diện cho mật mã hậu lượng tử, gọi tắt là PQC.

## Slide 2. Mục lục

Bài trình bày gồm bốn phần. Phần một nêu vì sao cần cách thiết lập khóa mới, và cơ chế hoạt động của BB84 và ML-KEM. Phần hai phân tích cơ chế bảo mật và trình bày cách nhóm thực nghiệm. Phần ba phân tích kết quả đo. Phần cuối bàn về đánh đổi khi triển khai và kết luận.

## Slide 3. Vì sao cần cách thiết lập khóa mới

Phần lớn trao đổi khóa hiện nay dựa vào RSA hoặc đường cong elliptic. Độ an toàn của chúng đến từ việc phân tích số lớn và tính logarit rời rạc là rất khó.

Tuy nhiên, thuật toán Shor cho thấy một máy tính lượng tử đủ lớn sẽ giải được cả hai bài toán. Đáng lo là kẻ tấn công có thể thu thập dữ liệu mã hóa ngay bây giờ, rồi chờ đến khi có máy đủ mạnh để giải mã.

Có hai hướng ứng phó. QKD đổi phương tiện, dùng trạng thái lượng tử để tạo khóa. PQC đổi bài toán, vẫn chạy trên máy tính thường. Từ đó nhóm đặt ba câu hỏi: giả định bảo mật nào, đo được gì, và cần hạ tầng nào.

## Slide 4. BB84: mã hóa bit và ví dụ đo

BB84 dùng hai cơ sở, Z và X. Mỗi cơ sở có hai trạng thái ứng với bit 0 và bit 1. Quy tắc quan trọng là: đo đúng cơ sở thì nhận đúng bit, đo sai cơ sở thì kết quả ngẫu nhiên và trạng thái ban đầu mất đi.

Bảng dưới là một ví dụ tám tín hiệu. Hàng đầu là lựa chọn của Alice. Các ô tô hồng là những vị trí Eve chặn, đo rồi gửi lại. Sau đó Bob đo ở cơ sở ngẫu nhiên của mình.

Khi so cơ sở, hai bên giữ các ô tô xanh, gồm năm vị trí. Trong đó vị trí 3 bị sai: Alice gửi bit 1, Eve đo sai cơ sở và gửi lại trạng thái khác, nên Bob đo ra 0. Vị trí 5 và 7 Eve cũng đoán sai cơ sở nhưng Bob tình cờ vẫn đo đúng. Vậy QBER của ví dụ là một trên năm, tức 20%.

## Slide 5. Lưu đồ thuật toán BB84

Đây là toàn bộ giao thức, cột trái là Alice, cột phải là Bob.

Bước một và hai diễn ra trên kênh lượng tử: Alice sinh bit và cơ sở ngẫu nhiên rồi gửi trạng thái, Bob đo ở cơ sở ngẫu nhiên. Đây là nơi Eve có thể can thiệp.

Từ bước ba trở đi chỉ dùng kênh cổ điển có xác thực. Bob công bố vị trí nhận được và cơ sở đã dùng, Alice báo vị trí nào trùng. Hai bên giữ lại các bit đó, gọi là sifting. Sau đó họ công khai một phần để ước lượng tỷ lệ lỗi Q.

Nếu Q vượt ngưỡng thì hủy phiên. Nếu không, hai bên hòa giải lỗi để hai chuỗi giống nhau, rồi khuếch đại riêng tư để loại phần Eve có thể biết. Hai bước này nhóm chưa mô phỏng.

## Slide 6. ML-KEM: tổng quan

ML-KEM là cơ chế đóng gói khóa gồm ba thuật toán. Bob chạy KeyGen, giữ kín dk và gửi khóa công khai ek. Alice chạy Encaps trên ek, thu được bí mật K và bản mã c, rồi gửi c. Bob chạy Decaps bằng dk để lấy lại đúng K.

Trên mạng chỉ có ek và c, tổng cộng khoảng 2,3 kilobyte, còn K không bao giờ được gửi đi.

Về tham số, mọi tính toán làm trên đa thức 256 hệ số, modulo 3329. ML-KEM-768 dùng vectơ ba đa thức. Hai slide sau đi vào từng thuật toán. Nhóm không tự cài đặt mà gọi thư viện pqcrypto.

## Slide 7. Lưu đồ KeyGen và Encaps

Bên trái là KeyGen. Bob sinh hai chuỗi ngẫu nhiên. Qua hàm băm G, chuỗi d cho ra hai hạt giống: rô dùng để dựng ma trận công khai A, còn xích-ma dùng để sinh các vectơ nhỏ s và e. Khóa công khai là t bằng A nhân s cộng e, kèm rô. Khóa bí mật chứa s và một số thành phần phục vụ Decaps.

Bên phải là Encaps. Alice kiểm tra khóa nhận được, sinh chuỗi m ngẫu nhiên, rồi băm m cùng với ek để ra bí mật K và hạt giống r. Từ r sinh nhiễu nhỏ, tính hai thành phần u và v. Chuỗi m được giấu trong v. Bản mã c là u và v sau khi nén.

Điểm cần nhớ: toàn bộ tính ngẫu nhiên khi mã hóa được suy ra từ m, nên bên nhận có thể mã hóa lại y hệt để kiểm tra.

## Slide 8. Lưu đồ Decaps

Decaps trước hết giải mã: lấy v trừ s chuyển vị nhân u. Kết quả bằng thông điệp cộng một phần nhiễu nhỏ. Mỗi hệ số của thông điệp chỉ là 0 hoặc khoảng một nửa q, nên chỉ cần làm tròn về mốc gần nhất là lấy lại đúng bit, như hình thanh bên phải.

Nhưng Bob chưa tin ngay. Họ băm m phẩy để ra K phẩy và r phẩy, rồi tự mã hóa lại. Nếu bản mã tạo lại trùng c thì trả về K phẩy. Nếu không trùng, tức c đã bị sửa hoặc tạo sai, thuật toán trả về một khóa giả ngẫu nhiên K gạch và không báo lỗi.

Vì phải làm thêm bước mã hóa lại nên Decaps là thao tác chậm nhất, điều này sẽ thấy ở phần kết quả.

## Slide 9. Hai mô hình bảo mật

Đây là khác biệt cốt lõi giữa hai hướng. QKD dựa vào quy luật vật lý của phép đo, và hướng tới an toàn theo lý thuyết thông tin, nghĩa là không phụ thuộc vào sức tính toán của kẻ tấn công. Nhưng điều đó chỉ đúng khi các giả định về thiết bị, xác thực và hậu xử lý được đáp ứng. ML-KEM là an toàn tính toán, dựa vào việc bài toán Module-LWE là khó.

Với nghe lén, QKD làm lộ sự can thiệp qua QBER. ML-KEM không phát hiện được ai đang nghe, nhưng người nghe không giải được.

Bốn slide sau đi vào từng cơ chế bảo vệ.

## Slide 10. Phát hiện nghe lén

Vì sao có thể phát hiện Eve? Eve không sao chép được một trạng thái lượng tử chưa biết, nên muốn lấy thông tin thì phải đo, mà lại không biết Alice dùng cơ sở nào.

Một nửa số lần Eve đoán đúng, không để lại dấu vết. Một nửa còn lại Eve đoán sai, trạng thái bị đổi, và khi Bob đo đúng cơ sở của Alice thì vẫn sai với xác suất một nửa.

Nhân lại, mỗi tín hiệu bị chặn gây lỗi với xác suất một phần tư. Vậy nếu Eve chặn tỷ lệ p thì QBER bằng p chia bốn. Khi kênh còn nhiễu e thì có thêm công thức bên phải. Đây là kỳ vọng để nhóm đối chiếu với số đo.

## Slide 11. Từ QBER đến khóa bí mật

Phát hiện lỗi chưa đủ. Câu hỏi là với tỷ lệ lỗi Q thì còn lấy được bao nhiêu khóa an toàn.

Cách tính thận trọng là coi mọi lỗi đều do Eve. Hai bên phải tốn một phần thông tin để sửa lỗi, rồi bỏ thêm một phần để xóa những gì Eve có thể biết. Theo Shor và Preskill, với mô hình lý tưởng và khóa rất dài, phần còn lại là một trừ hai lần entropy của Q.

Đường xanh là công thức đó, chấm đỏ là giá trị tại QBER nhóm đo được. Eve chặn 10% thì còn khoảng 66%, chặn 25% còn khoảng 33%, chặn một nửa thì không còn khóa. Đường này chạm 0 ở khoảng 11%, đó là ý nghĩa của ngưỡng. Lưu ý đây là cận lý thuyết, mô phỏng của nhóm không thực hiện hai bước xử lý này.

## Slide 12. ML-KEM chống sửa bản mã

Kẻ tấn công có hai kiểu. Nếu chỉ nghe, họ có ek và c, nhưng muốn lấy K thì phải giải bài toán Module-LWE.

Nếu chủ động, họ sửa c thành c sao rồi quan sát phản ứng của Bob để dò khóa bí mật. ML-KEM chặn việc này như sơ đồ: Bob giải mã, mã hóa lại, thấy không khớp thì trả về một khóa giả ngẫu nhiên thay vì báo lỗi. Kẻ tấn công không học được gì, còn hai đầu nhận hai khóa khác nhau nên bước xác nhận khóa của giao thức sẽ thất bại.

Cách làm này gọi là biến đổi Fujisaki–Okamoto. Tuy vậy nó không cho biết khóa công khai là của ai, đó là việc của xác thực.

## Slide 13. Xác thực

Bên trái là trường hợp không xác thực. Kẻ đứng giữa chặn khóa công khai của Bob và đưa cho Alice khóa của mình. Alice đóng gói vào khóa giả, còn kẻ giữa đóng gói một bí mật khác gửi Bob. Mỗi nửa đều chạy đúng, nhưng Alice và Bob đang nói chuyện với kẻ giữa chứ không phải với nhau.

Bên phải là cách khắc phục. Bob ký lên khóa công khai, Alice kiểm tra chữ ký trước khi đóng gói, và cuối cùng hai bên xác nhận khóa bằng mã xác thực trên toàn bộ phiên.

QKD không tránh được yêu cầu này: kênh cổ điển phải được xác thực, thường bằng khóa chia sẻ trước. Ngoài xác thực còn phải bảo vệ điểm cuối, nguồn ngẫu nhiên và vòng đời khóa.

## Slide 14. Thiết kế thực nghiệm

Mọi số liệu đi theo một đường: cấu hình và seed, chạy thí nghiệm, ghi file CSV thô, kiểm tra và thống kê, rồi mã tự vẽ hình.

Với BB84, nhóm quét riêng từng yếu tố Eve, nhiễu, mất tín hiệu, gồm 14 cấu hình. Ngoài ra còn quét đồng thời Eve và nhiễu, gồm 15 cấu hình. Mỗi cấu hình 10 lượt, mỗi lượt 100.000 tín hiệu.

Với ML-KEM, mỗi thao tác được đo 1.000 lần sau 50 lượt làm nóng, và nhóm đo thêm một lượt thứ hai để xem kết quả ổn định đến đâu.

## Slide 15. Thuật toán trong mã nguồn

Hai lưu đồ này là đúng các vòng lặp trong mã của nhóm.

Bên trái là mô phỏng BB84. Với mỗi tín hiệu, chương trình sinh bit và cơ sở, xét xem tín hiệu có bị mất không. Nếu không, lần lượt áp dụng Eve với xác suất p, lật bit với xác suất e, rồi Bob đo. Chỉ vị trí trùng cơ sở mới được đếm. Hết N tín hiệu thì tính QBER và ghi CSV.

Bên phải là phép đo ML-KEM. Chương trình kiểm tra thư viện, nếu thiếu thì dừng chứ không thay bằng thuật toán khác. Sau 50 lượt làm nóng, đo riêng từng thao tác 1.000 lần, mỗi lượt đều kiểm tra hai bí mật trùng nhau.

## Slide 16. Kết quả 1: QBER theo Eve

Trục ngang là tỷ lệ tín hiệu Eve chặn, trục dọc là QBER. Chấm xanh là số đo, đường nét đứt là kỳ vọng p chia bốn. Hai bên gần như trùng nhau, lệch lớn nhất chỉ 0,05 điểm phần trăm. Khi Eve chặn toàn bộ, QBER là 25,02%.

Điểm đáng chú ý: đường ngưỡng 11% chỉ bị vượt khi Eve chặn hơn 44% tín hiệu. Nghĩa là nếu Eve chỉ nghe một phần, phiên vẫn được chấp nhận. Vì vậy giao thức thật còn cần khuếch đại riêng tư để loại phần thông tin Eve có thể đã biết. Ngưỡng 11% ở đây là tham số minh họa của chương trình.

## Slide 17. Kết quả 2: Eve và nhiễu cùng lúc

Trên thực tế kênh luôn có nhiễu, nên nhóm làm thêm thí nghiệm cho Eve và nhiễu xuất hiện cùng lúc. Ba đường là ba mức nhiễu 0, 5 và 10%.

Nhìn quanh ngưỡng 11%: nhiễu 10% mà không có Eve cho QBER 10,01%. Nhiễu 5% cộng Eve chặn một phần tư cho 10,67%. Hai tình huống rất khác nhau nhưng con số gần nhau, nên chỉ nhìn QBER không biết được nguyên nhân.

Hệ quả thứ hai là kênh càng nhiễu thì càng ít chỗ trống. Không nhiễu thì Eve phải chặn hơn 44% mới vượt ngưỡng. Với nhiễu 10%, chỉ cần khoảng 5% là phiên bị hủy. Vì vậy hệ thống QKD phải coi mọi lỗi như có thể do kẻ nghe lén.

## Slide 18. Kết quả 3: nhiễu và mất tín hiệu

Hình trái: chỉ có nhiễu, QBER đi đúng theo xác suất lật bit.

Hình phải: chỉ mất tín hiệu. Đường xanh dương là tỷ lệ giữ tính trên số đã gửi, giảm theo một trừ l chia đôi. Đường xanh lá là tỷ lệ tính trên số Bob nhận được, luôn quanh 50%. Ví dụ mất 80% thì chỉ còn giữ 9,99% số gửi, nhưng vẫn là 50,04% số nhận, và không có bit nào sai.

Tức là hai loại suy giảm ảnh hưởng hai thứ khác nhau. Mất tín hiệu làm khóa sinh ra ít đi. Nhiễu quyết định phiên có được chấp nhận hay không.

## Slide 19. Kết quả 4: độ trễ ML-KEM

Trung vị của KeyGen là 59,9 micro giây, Encaps 71,8 và Decaps 87,8. Cột p95 nghĩa là 95% số lần đo không vượt quá giá trị này.

Decaps cao nhất. Theo chuẩn FIPS 203, Decaps không chỉ giải mã mà còn mã hóa lại để kiểm tra bản mã có hợp lệ không, nên nhiều việc hơn.

Ghép cả ba thao tác của cùng một lượt thì trung vị là 219,9 micro giây, tức chưa đến một phần tư mili giây. Đổi lại phải truyền 2.272 byte. Vậy với ML-KEM, phần tính toán rất nhỏ, còn độ trễ thực tế phụ thuộc nhiều vào mạng và giao thức.

## Slide 20. Kết quả 5: phân bố độ trễ

Hình trái cho biết tại mỗi mốc thời gian đã có bao nhiêu phần trăm lượt hoàn tất. Đường càng dốc thì thời gian càng tập trung. Hình phải phóng to 10% lượt chậm nhất.

Decaps có p99 131,4 micro giây và 40 trên 1.000 lượt vượt 100 micro giây, so với 6 lượt của KeyGen. Mốc 100 chỉ để đối chiếu.

Một lưu ý khi phân tích: không nên cộng p95 của từng thao tác. Cộng theo lượt rồi lấy phân vị được 243,3, còn cộng thẳng ba p95 được 246,8.

## Slide 21. Kết quả 6: đo lặp lại

Để biết số đo ổn định đến đâu, nhóm đo lại một lượt độc lập. Cùng CPU và cùng thư viện, nhưng hệ điều hành đã đổi phiên bản kernel.

Thứ tự ba thao tác giữ nguyên. Trung vị tăng khoảng 5 đến 6%, còn p95 tăng 23 đến 28%. Nhóm chưa tách được nguyên nhân là do kernel hay do trạng thái máy.

Kết luận là có thể tin vào thứ tự và cỡ độ lớn, nhưng không nên coi một con số micro giây là hằng số. Đặc biệt phần đuôi phụ thuộc mạnh vào môi trường.

## Slide 22. Yêu cầu hạ tầng

Đây là câu hỏi thứ ba. Khác biệt lớn nhất là phần cứng. QKD cần nguồn phát, máy đo và liên kết lượng tử giữa hai điểm, ứng dụng lấy khóa qua giao diện như ETSI GS QKD 014. ML-KEM chỉ cần cập nhật thư viện và giao thức trên hạ tầng đang có.

Do đó khi mở rộng, QKD phải thêm theo từng liên kết, còn ML-KEM theo tải máy chủ.

Chi phí và cự ly nhóm chưa đo, nên phần này chỉ đối chiếu định tính và không chấm điểm.

## Slide 23. Khi nào cân nhắc phương án nào

Từ các yêu cầu trên, có thể định hướng bằng ba câu hỏi. Một, có dựng được liên kết lượng tử giữa hai điểm không. Hai, có cần bảo đảm vượt ra ngoài giả định tính toán không. Ba, có kiểm soát và kiểm định được thiết bị không.

Chỉ cần một câu trả lời là không, lựa chọn thực tế là ML-KEM trong một giao thức có xác thực. Nếu cả ba đều có, QKD đáng được đánh giá, và có thể kết hợp với PQC.

Đây là gợi ý định tính của nhóm, không phải kết luận từ số đo.

## Slide 24. Đề xuất đo đầu cuối

Hai con số của nhóm chưa so sánh được với nhau, nên để so sánh công bằng cần đo ở mức ứng dụng: từ lúc gửi yêu cầu đến lúc hai đầu có khóa dùng được.

Cần giữ cùng mốc bắt đầu và kết thúc, ghi rõ mạng, thiết bị và cách xác thực, phân biệt khóa có sẵn với khóa phải sinh mới, và báo cáo cả timeout lẫn tỷ lệ thất bại.

Đây là đề xuất, nhóm chưa thực hiện.

## Slide 25. Hướng tích hợp lai

Hai hướng không nhất thiết loại trừ nhau. Một cách là đưa vật liệu khóa từ QKD và bí mật từ ML-KEM vào cùng một hàm kết hợp khóa, để ra khóa phiên. Chữ ký số như ML-DSA có thể dùng ở lớp xác thực.

Mục tiêu là nếu một nguồn gặp vấn đề thì nguồn kia vẫn bảo vệ được khóa, nhưng điều này chỉ đúng khi cách kết hợp đã được thẩm định.

Phần này là hướng mở rộng, nhóm chưa triển khai và chưa đo.

## Slide 26. Kết luận

Nhóm xin trả lời ba câu hỏi đặt ra ở đầu.

Một, về giả định bảo mật: QKD dựa vào vật lý của phép đo và giả định thiết bị, ML-KEM dựa vào độ khó tính toán, và cả hai đều cần xác thực.

Hai, về số đo: mô phỏng BB84 khớp công thức, cho thấy QBER không tự phân biệt nhiễu với nghe lén. ML-KEM mất khoảng 60 đến 88 micro giây mỗi thao tác.

Ba, về hạ tầng: QKD cần liên kết lượng tử, ML-KEM dùng hạ tầng sẵn có. Nhóm chưa kết luận bên nào nhanh hơn, vì chưa đo cùng một đại lượng.

## Slide 27. Tài liệu tham khảo

Đây là các tài liệu chính nhóm sử dụng. Mã nguồn và hướng dẫn chạy lại nằm tại địa chỉ GitHub trên slide.

## Slide 28. Cảm ơn

Phần trình bày của Nhóm 12 đến đây là hết. Cảm ơn thầy cô và các bạn đã lắng nghe. Nhóm em rất mong nhận được câu hỏi và góp ý.

## Slide 29. Dự phòng: thời gian mô phỏng

Chỉ dùng khi được hỏi. Eve chặn nhiều thì vòng lặp lâu hơn vì thêm phép đo và gửi lại. Mất tín hiệu nhiều thì nhiều tín hiệu dừng sớm. Tuy nhiên xu hướng không đơn điệu: ở mức mất 10% lại chậm hơn đối chứng. Đối chứng là cấu hình chạy đầu tiên, và thời gian còn phụ thuộc trạng thái máy, nên nhóm không kết luận thêm.

## Slide 30. Dự phòng: tổng ghép và độ phân tán

Chỉ dùng khi được hỏi. Với mỗi lượt, nhóm cộng thời gian ba thao tác rồi mới lấy phân vị. Độ lệch chuẩn cho biết các lượt dao động quanh nhau bao nhiêu, còn sai số chuẩn cho biết giá trị trung bình chắc chắn đến mức nào.

---

## Chuẩn bị cho phần hỏi đáp

**QKD và PQC, cái nào nhanh hơn?**
Nhóm không kết luận được. Một bên là mô phỏng, một bên là thời gian chạy thư viện. Muốn so sánh phải đo đầu cuối (slide 24).

**Mô phỏng này có phải mô phỏng lượng tử không?**
Không. Đây là mô hình xác suất trên bit và cơ sở đo, chưa có thiết bị quang, hòa giải thông tin hay khuếch đại riêng tư.

**Vì sao Eve nghe một phần vẫn được chấp nhận?**
Vì ngưỡng chỉ giới hạn lượng lỗi. Giao thức thật dùng khuếch đại riêng tư để rút ngắn khóa, loại phần thông tin có thể đã lộ.

**Ngưỡng 11% lấy ở đâu?**
Trong chương trình đây là tham số cấu hình để gắn nhãn minh họa. Con số này trùng với điểm cận Shor–Preskill 1 − 2h(Q) bằng 0 (slide 11). QBER dưới ngưỡng không chứng minh khóa an toàn.

**Số liệu trên slide có khác báo cáo không?**
BB84 và ML-KEM lượt 1 dùng đúng dữ liệu ngày 17/12 như báo cáo. Thí nghiệm Eve và nhiễu cùng lúc (slide 17), lượt đo ML-KEM thứ hai (slide 21) và đường cận khóa bí mật (slide 11) là phần làm thêm sau báo cáo. Số kiểm thử tăng từ 75 lên 82 do thêm test cho phần này.

**Vì sao đo lại thì p95 cao hơn?**
Nhóm chưa xác định. Hai lượt khác phiên bản kernel, và trạng thái máy cũng có thể ảnh hưởng.
