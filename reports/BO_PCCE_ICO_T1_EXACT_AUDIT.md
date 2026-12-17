# Audit hữu hạn của PCCE-ICO T1 và một phản ví dụ cho việc dùng LP như chứng nhận

## Câu hỏi và phạm vi
Kiểm tra trực tiếp luật của **toàn bộ transcript** (actions và feedback), không mô phỏng Monte Carlo và không dùng dữ liệu holdout. Chọn 6 cặp mô hình Bernoulli hai nhánh (một luật không đổi, đổi dấu, chỉ một nhánh mang thông tin, bất đối xứng, hai tình huống có endpoint 0 hoặc 1); 5 policy (cố định, xen kẽ, chọn theo feedback mới nhất, đổi nhánh khi nhận 0, ngẫu nhiên theo feedback mới nhất); T=1,…,6 và các cap phân biệt trong {0,1,2,3,T,T+1}. Tất cả xác suất routing/feedback bội của 1/4. Mọi bảng terminal dùng mẫu số 16^T, kiểm tra đại số bằng số nguyên. Các policy chỉ để kiểm định mô hình: **không giả định chúng δ-correct**.

## Kết quả tái lập
- Trên 180 bộ model/policy/horizon và **930** hàng khi thêm cap: luật ideal = luật clean; tổng lần chỉnh sửa lý tưởng theo kỳ vọng = tổng occupation counts sạch nhân TV cục bộ. Không vi phạm TV(transcript) ≤ Pr(ideal mismatch > C) ≤ E[mismatch]/(C+1), cap đường đi, clean-alt parity khi C=0 và parity hoàn toàn khi cap≥T.
- 363 hàng có TV thực dương, 567 bằng 0; trên 205/930 hàng coupling tail *lớn hơn nghiêm ngặt* TV thật. Đây là tính chất của mô hình/đối thủ, không phải 363 ca thắng hay 567 ca thất bại.
- 240 oracle Gaussian fixed-design (float64) đối chiếu closed form minimum integer pulls với exhaustive integer counts; 156 trường hợp khả thi cho relaxation, 84 không, không sai khác. Đây là phép round/intersect cho thiết kế tĩnh; không ép E[N] của policy thích nghi thành số nguyên.
- Một lần chạy mất dưới một giây CPU cho riêng bộ kiểm tra; chạy lại trong thư mục sạch cho cùng raw bảng. Dòng CSV "transcript_L1_num" biểu diễn **hai lần** TV nhân denominator. Không có inference từ seed hay bootstrap.

## Phản ví dụ mới: hai ràng buộc cần đồng thời vẫn không đủ
Σ n KL và Σ n TV trên *cùng cặp model* có thể cùng vượt ngưỡng, nhưng thông tin đáng tin cậy vẫn quá ít. Hai nhánh Gaussian SD=.1, μ=(.1,0), μ′=(.101,1), lịch (1000,1), cap C=4, δ=.05. Nhánh thắng khác nhau, KL=50.05>2.65, tổng TV=4.9894>4.5. Trong thế giới μ′, thay một lần đo nhánh 1 bằng draw theo μ làm KL transcript còn .05: Pinsker và Le Cam cho max error ≥.42094. Chính xác hơn cho **hai thế giới được phép tấn công**, đặt E_t=((μ_t−μ′_t)/σ)^2, bỏ min(2C,T) phần tử có E_t lớn nhất. Hai đối thủ chia các slot đã bỏ thành hai phần, mỗi thế giới chỉnh tối đa C, và mô phỏng đúng luật của thế giới bên kia trên phần được giao. Do đó hai observed laws trùng trên union; ngoài union là hai product Gaussian có Mahalanobis distance sqrt(E_rem). Bayes error equiprior chính xác của *cặp tấn công đã dựng* bằng Φ(−√E_rem/2), là lower bound cho max error toàn mô hình. Muốn δ-correct cần E_rem≥4[Φ^−1(1−δ)]². Ví dụ E_rem=.0993 thay vì 10.82217 cần; error ≥.43740. Không khẳng định đây là worst attack, hay thiết kế đạt cận là đủ. Không thay counts tĩnh bằng E[N] trên policy thích nghi. Bài học: một probe hiếm có thể tạo KL lớn nhưng mất ngay dưới cap; guard nên chặn concentrated evidence.

## Chạy
python experiments/crkpe/ico_t1_exact.py --out /tmp/ico-new-empty
