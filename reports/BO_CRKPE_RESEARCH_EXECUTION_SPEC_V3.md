---
title: "Research Execution Specification"
subtitle: "Bayesian Optimization với số phép thay thế bị chặn, biên độ không bị chặn • V3.0"
lang: vi
---

# 0. Quyết định nghiên cứu

**Chọn một bài toán chính:** tìm tốc độ minimax của cumulative regret cho Matérn Bayesian optimization khi adversary được thay tối đa \(C_{\mathrm{cap}}\) phản hồi bằng giá trị lớn tùy ý, kể cả khi biết nhiễu sạch hiện tại. Người học biết một **cận trên**, không biết số lần thực tế và không biết vị trí. Phương pháp làm việc: **CR-KPE** (Clipped, Regularized Kernel Phased Elimination).

**Mục tiêu lý thuyết:** với \(B,\sigma,d,\nu,\ell\) cố định dương và miền lập phương, khớp hai số mũ trong
\[
\widetilde\Theta\!\left(\min\!\left\{T,\;
T^{(\nu+d)/(2\nu+d)}+
C_{\mathrm{cap}}^{\nu/(\nu+d)}T^{d/(\nu+d)}\right\}\right).
\]
Đây là **ứng viên định lý kèm chứng minh sơ bộ**, chưa được kiểm tra độc lập đầy đủ, chưa kết luận novelty, chưa có kết quả benchmark của CR-KPE. Không có cơ sở để gán 90% xác suất Uỷ ban NeurIPS sẽ nhận bài. Không hạ tiêu chuẩn: bản thảo chỉ được xếp **SUBMIT** nếu qua các gate về proof, prior art, kết quả và tái lập ở §8.

**Tại sao đổi hướng:** nếu phải đợi median có đa số sạch ở từng arm, certifier tốn nhiều lượt trước khi có thể loại ứng viên. Thay vì bắt từng arm tự chống nhiễu, CR-KPE chặn ảnh hưởng từng phản hồi lên toàn bộ kernel estimate bằng hai thao tác có vai trò tách biệt: chặn biên độ đầu vào, rồi dùng thiết kế giảm leverage. Điều chỉnh regularization theo quy mô nhiễu tạo ra một bài toán cân bằng bias và ảnh hưởng cực đại, không phải thêm một alarm.

# 1. Kiểm toán repo và quyết định giữ/dừng

- [Repo](https://github.com/lhaochen118-ship-it/BayesianOptimization). HEAD của _main_ là **a33e8539975ca021b359cd152f76ceb0563c5c45**, chỉ có README. Nhánh nghiên cứu **claude/dazzling-hawking-e8usvk**, pin **0ce5c21f431ff538bc4f765da5d8fd106de02535**. [Cây nguồn pin SHA](https://github.com/lhaochen118-ship-it/BayesianOptimization/tree/0ce5c21f431ff538bc4f765da5d8fd106de02535). Bản review không sửa code hay dữ liệu cũ; spec và queue được lưu riêng trên nhánh nghiên cứu.
- Đọc ledger, kết quả F12/F16/F18, các báo cáo lý thuyết & tái lập, định tuyến dữ liệu ở _experiments/frpe_finite_screen.py_ và lớp corruption. [Ledger](https://github.com/lhaochen118-ship-it/BayesianOptimization/blob/0ce5c21f431ff538bc4f765da5d8fd106de02535/reports/FRPE_PAPER_CLAIMS_LEDGER.md) · [D2–D5](https://github.com/lhaochen118-ship-it/BayesianOptimization/blob/0ce5c21f431ff538bc4f765da5d8fd106de02535/reports/FRPE_D2_D5_THEORY.md) · [Reproduce](https://github.com/lhaochen118-ship-it/BayesianOptimization/blob/0ce5c21f431ff538bc4f765da5d8fd106de02535/reports/FRPE_REPRODUCE.md).

| Bằng chứng tại SHA trên | Cách dùng đúng |
|:--|:--|
| F12, 2 arm, 3 thay thế: tại \(T=50\,000\), regret/lượt FC[0] ≈ 0,500; FRPE-Med ≈ 0,0050 | Giữ làm regression test về lock-out. Không kết luận tỷ lệ thắng benchmark. |
| F16, \(T=500\,000,C=64\): FRPE-Med/FC[0] ratio of means 0,274 (RBF), 0,380 (Matérn-3/2); thắng 27/30 và 24/30 seed | Bằng chứng có tín hiệu ở horizon dài, một họ tấn công, cap bằng đúng \(C\). |
| F16, sạch \(T=50\,000\): FRPE-Med ~10,23× (RBF), ~4,72× (Matérn-3/2) so với FC[0] | Giá phải trả khi chứng nhận. Đây là cấu hình \(C_{\mathrm{cap}}=0\), chưa đo giá triển khai với cap dương. |
| Gộp F16/F18, RBF \(T=200\,000,C=8\), hybrid rc=5: ratio of means 0,407 nhưng trung vị tỷ số theo seed 2,988, chỉ thắng 18/60 | Không đồng nhất lợi ích giảm rủi ro đuôi với lợi ích cho seed điển hình. |
| FRPE-T1 có bound vượt mức trivial qua \(10^8\) theo kiểm tra của repo; D15 alarm rất ít kích hoạt | Không thêm grid tuning cho alarm. D24 chỉ dùng để tách hiệu ứng của forced exploration. |
| Runner cũ nối C thực tế vào cap của policy, và chưa log coverage đầy đủ của certifier bên trong hybrid | Sửa harness trước khi benchmark mới; dùng kết quả cũ như historical, không gộp với confirmatory. |

Rủi ro kỹ thuật: một số đường chạy sao chép lịch sử mỗi round, dễ thành \(O(T^2)\); kiểu ADD cần phân phối hành động, không coi cấu hình ADD thiếu đầu vào là stress test thực. Các claim cũ tự audit là đầu vào, không phải định lý đã công bố. Lập luận disjoint supports ở D5 không được chuyển thẳng sang Gaussian/RBF RKHS liên tục: các hàm analytic khác 0 không có compact support trên miền mở liên thông.

# 2. Landscape, prior art và lựa chọn

1. **Minimax theo số lần thay thế, Matérn, known cap** — ưu tiên. Khe hở là upper và lower trong *cùng* mô hình, với cả upper thực thi và matched lower cho learner ngẫu nhiên. Chứng minh Gaussian coupling thuộc adversary thấy phản hồi sạch. Trùng một số mũ với ADD không đồng nghĩa cùng định lý.
2. **Chứng nhận đối sánh theo cặp (gap certificate)** — biến thể thực dụng và phép kiểm tra cơ chế của hướng 1. Dùng đúng leverage của chênh lệch, có thể loại sớm hơn biên điểm. Không được gọi là đóng góp novelty độc lập nếu chỉ áp dụng support function/top-C.
3. **Deletion geometry** — nhánh dự phòng lý thuyết. Fixed design không nhiễu: hai tín hiệu đối nghịch có cùng transcript FREQ-C **khi và chỉ khi** vector giá trị của chúng khác nhau ở tối đa \(2C\) tọa độ. Thuận: hai Hamming balls giao nhau ⇒ bất đẳng thức tam giác. Nghịch: chia các tọa độ khác nhau thành hai tập ≤ C và trộn hai vector. Đây là coding argument chuẩn; chỉ đáng thành paper nếu mở được optimal design/gap modulus với nhiễu hoặc chứng minh adaptive gap. Không implement MILP ở Wave 0.
4. **Unknown cap / adversary không thấy nhiễu** — không phải claim của bài chính. Fast–Slow đã xử lý unknown cap ở mô hình tổng biên độ ADD. Negative result nội bộ D2 không nói rằng *mọi* phương pháp không biết cap đều bất khả; chỉ loại một dạng thích nghi/oracle bound trong điều kiện xác định. Chỉ xét oracle audit hoặc randomization giả định khác nếu có tình huống thật cần nó.

## 2.1 Tài liệu gốc phải có trong novelty ledger

| Nguồn | Kết quả liên quan và điểm phân biệt bắt buộc |
|:--|:--|
| [Bogunovic, Krause & Scarlett, AISTATS 2020](https://proceedings.mlr.press/v108/bogunovic20a.html), §5 | Fast–Slow GP-UCB với unknown corruption trong ADD. Không dùng làm chứng minh cho FREQ. |
| [Bogunovic et al., NeurIPS 2022](https://arxiv.org/abs/2202.01850), Alg. 1, Thm. 3, Table 1 | Robust phased elimination/variance design trong ADD. Giải thích khác biệt giữa khai thác cap magnitude và clip + giới hạn đếm; đối chiếu λ và số mũ, không nhận novelty cho phased elimination. |
| [Ezzerg et al., ICML 2026](https://proceedings.mlr.press/v306/ezzerg26a.html) | Baseline FREQ/RCGP-UCB với P-IMQ. Đọc lại assumptions, FC/A2 và phụ lục trước khi ghi bảng rate; không đồng nhất FC[0] heuristic với lý thuyết known cap. |
| [Vakili et al., NeurIPS 2021](https://proceedings.neurips.cc/paper_files/paper/2021/file/b1300291698eadedb559786c809cc592-Paper.pdf), [Vakili et al., AISTATS 2021](https://proceedings.mlr.press/v130/vakili21a.html) | Greedy maximum-variance design và spectral information gain là thành phần đã biết. Kiểm tra bound **đồng đều theo λ**, không thay λ vào một phát biểu chỉ dùng λ cố định. |
| [Scarlett, Bogunovic & Cevher, COLT 2017](https://arxiv.org/abs/1706.00090); [Cai & Scarlett, ICML 2021](https://arxiv.org/abs/2008.08757) | Clean Matérn lower; corrupted lower của công trình sau trong ADD và cho deterministic learner ở kết quả tương ứng. Dùng chúng để so sánh, không trích như lower của mô hình Gaussian FREQ-VA. |
| [He et al., NeurIPS 2022](https://papers.nips.cc/paper_files/paper/2022/file/df5f94d6ac6e13d830d70536cde9f0d2-Paper-Conference.pdf); [Ye et al., ICML 2023](https://proceedings.mlr.press/v202/ye23d.html) | Confidence weighting và robust nonlinear OFU là đối chứng chống novelty giả. **Clip + confidence weighting** trên feature factor hữu hạn có thể đã cho dạng \(C\gamma\) ở λ cố định; \(C\gamma\) một mình không đủ làm paper. |
| [Srinivas et al., GP-UCB](https://arxiv.org/abs/0912.3995) | Clean sanity baseline và định nghĩa information gain, không phải SOTA robust. |

**Gate novelty:** tìm theo forward/backward citations của RCGP 2026, RGP-PE và công trình clean MVR, thêm truy vấn “replacement/frequency corruption”, “strong/value-adaptive adversary”, “clipping/truncation”, “regularization-dependent information gain”, “minimax Matérn”. Bảng commit nguồn có PDF version, theorem/eq., cột attacker timing, noise, budget, objective, randomization, upper/lower, khác biệt. Soát tối thiểu 12 nguồn trực tiếp có liên quan, ghi ngày và truy vấn; tối đa 2 ngày cho vòng đầu. Nếu một công trình đã có matched FREQ-VA exponent cùng giả định, **STOP tuyên bố minimax mới**, chỉ tiếp tục khi xác lập một đóng góp khác không phải đổi tên.

# 3. Hợp đồng toán học

- **Tối đa hóa.** \(x_t\in X\), kernel \(k(x,x)\le1\), \(f\in\mathcal H_k,\ \|f\|\le B\); \(r_t=f^*-f(x_t)\in[0,2B]\); \(R_T=\sum r_t\). \(T,B,\sigma,k,C_{\mathrm{cap}}\) là public; \(0\le C_{\mathrm{cap}}\le T\). Policy không có quyền đọc \(f\), clean tape, actual C hoặc vị trí thay thế. Benchmark có thể biết các giá trị này ở simulator/metrics.
- **Ghost clean tape:** \(z_t=f(x_t)+\varepsilon_t\), nhiễu có mgf điều kiện ≤ \(\exp(\sigma^2 u^2/2)\) theo filtration trước noisy draw (chứa lịch sử/choices đã qua và \(x_t\), không chứa \(\varepsilon_t\)). Adversary FREQ-VA nhìn \(z_t\), rồi để nguyên hoặc thay \(y_t\) bằng số thực bất kỳ. QA chọn thay thế trước khi thấy giá trị sạch hiện tại; ADD là mô hình riêng. Tie-breaking theo arm ID nhỏ; thật sự finite, repeated arm IDs hợp lệ; NaN là input error, ±Inf chỉ nhận ở test clipping mở rộng.
- **Lower:** chọn i.i.d. \(N(0,\sigma^2)\), \(\sigma>0\); adversary có RNG độc lập, biết \(f\) và \(z_t\), không cần seed policy. Định lý upper tổng quát hơn về nhiễu. Không dùng cùng lower để tuyên bố QA minimax.
- **Thiết kế:** arm set \(A_h\), \(h=0,\ldots\), block kế hoạch \(1,2,4,\ldots\), block cuối \(\min(2^h,\mathrm{remaining})\). Chọn toàn bộ actions **trước** observation đầu block, không thay lịch khi \(y\) thay. Lập distribution/seed policy trước block; engine không gọi hàm chọn cập nhật reward mỗi bước cho thiết kế. Fit chỉ trên block hiện tại ở V1. Nếu block cuối không còn quyết định sau fit, có thể skip fit nhưng vẫn phải giữ thiết kế cố định. Không dùng intersection elimination với width sai chuẩn.
- **Continuous:** chứng minh qua finite net được ấn định trước cho horizon, không giả vờ chạy infinite grid. Lấy \(s=\tfrac12\min(\nu,1)>0\). Chứng minh \(\|k_x-k_z\|_{\mathcal H}\le L_s\|x-z\|^s\) từ phổ Matérn và \(1-\cos u\le c_s|u|^{2s}\), với \(s<\min(\nu,1)\). Mesh đủ để sai số ký hiệu \(\eta_T=T^{-1}\) về reward (dùng cận \(BL_s\)) ⇒ regret chênh ≤ 1; \(\log |X_T|=O_{d,\nu}(\log T)\). Lưới lý thuyết không dùng làm benchmark CPU mặc định.
- **Clipping:** lấy \(L=B+\sigma\sqrt{2\log(4T/\delta)}\). Cùng một \(L\) cho mọi block và arm. Nếu \(\sigma=0\) dùng \(L=B\); là sanity case, không dùng Gaussian lower. Nếu \(B=0\), mọi \(f=0\), short-circuit về zero regret. \(\delta\in(0,1)\).

# 4. Theorem ledger & chứng minh để triển khai

## T1. Clipped KRR certificate — chứng minh sơ bộ

Với feature \(\phi(x)\), ma trận thiết kế \(\Phi\) có hàng \(\phi(x_i)^\top\), đặt \(V=\lambda I+\Phi^\top\Phi\), \(\hat\theta=V^{-1}\Phi^\top\operatorname{clip}(y,-L,L)\). Với \(u=\phi(x)\) hoặc \(u=\phi(x)-\phi(z)\), đặt \(w=\Phi V^{-1}u\), \(S_C(w)\) là tổng trị tuyệt đối lớn nhất của \(\min(C,n)\) phần tử. Cho \(H=\lceil\log_2(T+1)\rceil\) và \(Q=|X_T|^2+|X_T|\) (dùng \(Q=K\) nếu chỉ point certificates, chọn trước). Đặt \(q=\sqrt{2\log(4HQ/\delta)}\). Đồng thời cho mọi block và contrast được đăng ký:
\[
|\langle u,\hat\theta-f\rangle|
\le B\lambda\|V^{-1}u\|+\sigma q\|w\|_2+2L S_{C_{\mathrm{cap}}}(w).
\]

**Chứng minh.** Union bound mgf cho đủ T ghost noises, xác suất ít nhất \(1-\delta/2\) thì \(|z_t|\le L\). Khi đó \(\tilde y=z+e\) với support của \(e\) ≤ C và \(\|e\|_\infty\le2L\), bất kể adversary chọn support theo noise. Khai triển \(V(\hat\theta-f)=-\lambda f+\Phi^\top\varepsilon+\Phi^\top e\), dùng Cauchy–Schwarz hạng đầu. Tại đầu block \(\Phi,w\) đã cố định có điều kiện; lặp mgf của **toàn bộ ghost noises** cho \(w^\top\varepsilon\), hai đuôi rồi union bound theo \(H,Q\) mất ≤ \(\delta/2\). Hạng cuối bị chặn bằng top-C, do hộp \(\|e\|_\infty\le2L,\|e\|_0\le C\). Không đưa clean-only selection indicator vào martingale (lỗi D8). Với \(\sigma=0\) noise term bằng 0. Với \(\|w\|=0\) bỏ test tail, tránh chia 0.

## T2. Greedy max-variance ⇒ giới hạn leverage — chứng minh sơ bộ

Bắt đầu \(V_0=\lambda I\), \(\lambda\ge1\). Mỗi bước design chọn \(x_i=\arg\max_{x\in A}\phi(x)^\top V_{i-1}^{-1}\phi(x)\). Sau n điểm, \(D=\max_{x\in A}\phi(x)^\top V_n^{-1}\phi(x)\le\min\{1/\lambda,4\gamma_n(\lambda)/n\}\), với \(\gamma_n(\lambda)=\sup_{X^n}\frac12\log\det(I+K_n/\lambda)\).

**Chứng minh.** Decreasing variance ⇒ mọi greedy leverage trước update ≥ D. Determinant lemma ⇒ \(2\gamma_n\ge n\log(1+D)\). Do \(D\le1\), \(\log(1+D)\ge D/2\). Với point \(u=\phi(x)\), \(\|w\|_2^2=u^\top V^{-1}(\Phi^\top\Phi)V^{-1}u\le D\); \(\lambda\|V^{-1}u\|\le\sqrt{\lambda D}\); \(|w_i|\le D\) theo Cauchy–Schwarz trong \(V^{-1}\). Do đó point radius đơn giản
\[
b_n=(B\sqrt{\lambda}+\sigma q)\sqrt D+2L\min(C_{\mathrm{cap}},n)D.
\]
Contrast dùng tổng hai point radii hoặc T1 trực tiếp; contrast T1 không tự động ≤ bound thô trong mọi chế độ, vì vậy chỉ lấy min của **hai bound đã valid** trên cùng event đã tính. Nếu phát hiện sai PSD/tính toán âm quá tolerance, FAIL; không clamp âm ngoài khoảng roundoff.

## T3. Information gain đồng đều ⇒ upper Matérn — có điều kiện, gate bắt buộc

**T3a.** Cận cần dùng trên \(X=[0,1]^d\), kernel Matérn-\(\nu\) isotropic đã chuẩn hoá, một cận \(\gamma_n(\lambda)\lesssim (n/\lambda)^a\,\mathrm{polylog}(2+n/\lambda)\), \(a=d/(2\nu+d)\), **đồng đều cho \(1\le\lambda\le n\)**. Hằng số không được phụ thuộc n hay λ. Đối chiếu Phụ lục A1. Một cách chứng minh: viết \(k=k_J+k_{\mathrm{tail}}\) với rank ≤ J, \(k_{\mathrm{tail}}\succeq0\), \(\sup_x k_{\mathrm{tail}}(x,x)\lesssim J^{-2\nu/d}\) hoặc một bound có logs từ approximation numbers. Khi đó logdet ≤ \(J\log(1+n/\lambda)+(n/\lambda)\sup_x k_{\mathrm{tail}}(x,x)\) bằng determinant inequality/trace. Chọn \(J\asymp(n/\lambda)^a\). **Không suy ra uniform diagonal tail chỉ từ Mercer eigenvalues.** Nếu cần, dùng periodic Sobolev extension/dominating kernel; chứng minh restriction norm equivalence và PSD domination trước khi dùng Fourier tail. Nếu khớp giả định của Corollary 7 ở Phụ lục A1 chưa được xác minh, giữ kết quả generic theo \(\gamma_n(\lambda)\), không gắn minimax toàn miền.

**T3b.** Chọn \(m=\max\{1,\min(n,(n/\max(C_{\mathrm{cap}},1))^{2/(1+a)})\}\), \(\lambda=n/m\). Với \(C_{\mathrm{cap}}\le n\), bỏ polylog, \(b_n\lesssim m^{(a-1)/2}+(C_{\mathrm{cap}}/n)m^a\); hạng nhiễu ≤ hạng sạch cùng bậc do λ≥1 và B,σ cố định dương (hằng số/log). Lựa chọn m cân bằng hai hạng, hoặc chọn \(m=n\) ở clean regime. Khi \(C_{\mathrm{cap}}>n\), bound thô vẫn valid nhưng dùng \(2B\) là giới hạn regret từng lượt. Không làm số mũ clean phụ thuộc vào m trong báo cáo chính.

**T3c.** Eliminate point arm x **chỉ nếu** \(U(x)<\max LCB\) (hoặc contrast \(\widehat f(z)-\widehat f(x)-\beta(z,x)>0\) với một z). Trên event T1, mọi optimal arm còn lại; survivor có gap tối đa \(4b_n\) với point bound. Nếu dùng contrast cần giữ **union các lý do loại hợp lệ** với point rule, không thay point rule hẳn khi muốn kế thừa T3c. Block sau có tối đa \(2n\) lượt nên tích độ dài × gap; sum dyadic với số mũ dương, lấy \(\min(2BT,\cdot)\). Thêm mesh loss ≤ 1. Với expected upper chọn \(\delta=T^{-2}\) khi \(T\ge2\); event lỗi đóng góp ≤ \(2BT\delta\). T=1 dùng trivial. Nếu \(C_{\mathrm{cap}}=0\), \(\lambda=1\); suy ra clean exponent \(1-(1-a)/2=(\nu+d)/(2\nu+d)\).

## T4. Lower Gaussian FREQ-VA — chứng minh sơ bộ, phải kiểm tra đối kháng

**Bump lemma.** Chọn \(g\in C_c^\infty\), \(0\le g\le1,\ \max g=1\), support trong unit cube nhỏ. Dilation \(f_j(x)=\epsilon g((x-b_j)/r)\) có \(\|f_j\|_{\mathcal H}\le c\epsilon r^{-\nu}\) cho \(r\le1\); dùng Matérn RKHS Fourier weight \((\ell^{-2}+\|\omega\|^2)^{\nu+d/2}\), đổi biến \(r\omega\), rồi restriction. Đặt \(r\asymp(\epsilon/B)^{1/\nu}\) với hằng số đúng chiều để chuẩn ≤ B. Pack M supports rời nhau trong cube, \(M\gtrsim(B/\epsilon)^{d/\nu}\). Fix \(\epsilon\) dưới ngưỡng để \(M\ge4\). Không áp dụng compact support cho SE.

**Coupling lemma.** Chạy tham chiếu null \(N(0,\sigma^2)\) với learner ngẫu nhiên bất kỳ (seed giữ chung trong coupling) và cùng tham số public. Ở world j, sau khi thấy \(z\sim p=N(f_j(x),\sigma^2)\), xuất chính z với xác suất \(\min(1,q(z)/p(z))\), \(q=N(0,\sigma^2)\); phần còn lại lấy \(z'\sim(q-p)_+/\operatorname{TV}(p,q)\). Nếu TV=0, luôn giữ z. Đầu ra có luật q; mỗi thay thế có xác suất TV ≤ \(\epsilon/(\sigma\sqrt{2\pi})\) trong support, 0 ngoài support. Đây là adversary thông tin hợp lệ cho VA, không phải QA. Đếm số lần cần thay trong coupling lý tưởng (chưa cắt). Do các support rời nhau, lấy trung bình qua j cho \(\mathbb E N_j\le T\epsilon/(\sigma\sqrt{2\pi}M)\). Adversary thực ngừng thay khi đã dùng C lần; luật transcript thực/lý tưởng ghép được cho tới lần cần thay thứ \(C+1\), kể cả với learner ngẫu nhiên. Markov trên \(N_j\ge C+1\) để chặn xác suất tách transcript. Không dùng expected budget thay cho cap pathwise.

**Regret.** Trong null-law trajectory, regret theo \(f_j\) trung bình qua j ≥ \(T\epsilon(1-1/M)\). Tách transcript làm mất tối đa \(T\epsilon\) trên mỗi bad path. Nếu \(\epsilon=\kappa\min(B,\ B^{d/(\nu+d)}[\sigma C/T]^{\nu/(\nu+d)})\) với hằng \(\kappa>0\) đủ nhỏ và \(1\le C\le T\), trung bình xác suất tách ≤ 1/4, nên tồn tại j có expected regret ≥ \(T\epsilon/2\) (chỉnh hằng nhỏ nếu cần). Kết hợp clean lower tại cùng cap public vì adversary 0 thay thế hợp lệ, dùng max ≥ nửa sum. Đây là lower expected, không viết là high probability. Reviewer độc lập phải kiểm tra mọi điều kiện về n, r, σ, saturation và thông tin của adversary. Với C=0 giữ clean lower. Với σ thay đổi theo T không được bỏ hằng phụ thuộc σ.

## T5. Correctness thực dụng và counterexamples (bắt buộc)

- Point/gap certificates simultaneous: không bảo đảm coverage nếu lấy bandwidth/λ từ response trong block. λ schedule đã cố định trước; kernel learning chỉ là biến thể heuristic.
- Hai thế giới exact-indistinguishability với censoring trong repo là negative control, không là chứng minh T4. So sánh lower choose j của T4 với lower F12/D2 và Cai–Scarlett, xác định rõ phạm vi.
- Nếu \(\gamma\) của Matérn không xác minh được, mục tiêu dự phòng là có một theorem trên periodic/dominating kernel class được ghi rõ; không thay miền lén. Nếu Gaussian VA lower đã trùng hoặc sụp và không còn matched contribution, NO-GO flagship. SE, QA minimax và unknown cap là mục hạn chế, không phải kết quả.


# 5. Pseudocode và giao diện module

```text
input: X_immutable, kernel, horizon T, cap Ccap, B, sigma, delta, nu, d
assert 0 <= Ccap <= T; choose design and confidence profile ahead of runs
A = ordered IDs of X; L = B + sigma*sqrt(2 log(4T/delta)); t = 0
for planned in 1,2,4,... until t == T:
    n = min(planned, T-t)
    m = clip((n/max(Ccap,1))^(2/(1+d/(2*nu+d))), 1, n)
    lam = n/m                           # baseline variant: 1, frozen by manifest
    schedule, V, D = greedy_design(A,n,lam,tie_break=min_arm_id)
    snapshot_hash(schedule, A, lam, Ccap) # before any of these observations
    y = [env.query(x) for x in schedule] # no reward-driven redesign inside batch
    t += n
    if t == T: break
    z = clip(y,-L,L); theta = stable_solve(V, Phi.T @ z)
    C = min(Ccap, n); b = (B*sqrt(lam)+sigma*q)*sqrt(D)+2*L*C*D
    mark_point = {x in A : mu(x)+b < max_z(mu(z)-b) - numerical_margin}
    mark_pair  = {}                       # OFF for theorem reference policy
    if contrast_profile_enabled:
        for ordered (u,x) in predeclared deterministic pair family:
            h = phi(u)-phi(x); v = stable_solve(V,h); w = Phi@v
            lower = h@theta - B*lam*norm(v) - sigma*q*norm(w)
                    - sum_top_C(L*abs(w) + w*z)
            if lower > numerical_margin: mark_pair.add(x)
    A_next = A minus (mark_point union mark_pair)
    if A_next empty: latch invalid/numerical failure; do not fabricate a pass
    record diagnostics; A = A_next
output regret (evaluator only), selected IDs, final A, telemetry, hashes
```

**Signed contrast.** Với \(z\) là observation *đã clip*, ghost \(g_i\in[-L,L]\). \(w^\top(g-z)\) đóng góp vào upper ≤ \(\sum_{\text{top }C}(L|w_i|-w_iz_i)\); phần lower đối xứng dùng dấu cộng. Đây là support function chính xác của **box relaxation**, không phải bound tối ưu của RKHS/noise coupling thật. Scores không âm, không đụng luận chứng ghost mgf vì \(w\) được chọn trước. Với C=0, tất cả các top-C terms bằng 0. Optional forced-bad và per-arm tighter clipping tắt mặc định. Nếu bật forced-bad \(|y_i|>L\), dùng tất cả các chỉ số chắc chắn này rồi chỉ tối đa hóa trên budget còn lại; quá cap nghĩa là flag invalid/noise event failed, không quietly delete. Không coi \(y_i=\pm L\) là forced-bad.

| File đề xuất (chưa có trong repo) | Contract, không tự đổi schema |
|:--|:--|
| `src/bo_research/crkpe/config.py` | Frozen `CRKPEConfig`: `kernel_id,T,C_cap,B,sigma,delta,nu,d,design_mode,width_mode,seed`. Reject cap ngoài [0,T], NaN/non-PSD. Không có `C_actual`. |
| `src/bo_research/crkpe/design.py` | `plan(active_ids,n,lam,features)->Design(ids,chol,post_D,counts,hash)`. Cholesky hoặc verified Sherman–Morrison (rank-one); tie tolerance \(10^{-12}\), chọn ID nhỏ trong tolerance. Nếu dùng approximate greediness, log residual và viết lại T2 với tolerance; exact V1 ưu tiên. |
| `src/bo_research/crkpe/widths.py` | `fit(design,y,config)`, `point_width(fit)`, `contrast(fit,a,b,mode)`; `sum_top_c` hỗ trợ C=0/>n; kiểm tra point fallback. Feature factor phải dựng lại toàn bộ Gram tới tolerance, không dùng sparse approximation âm thầm. |
| `src/bo_research/crkpe/policy.py` | `plan_epoch`, `observe_epoch`, `active_ids`; policy không có object chứa clean reward/adversary. `ctx` metadata không lộ actual C. |
| `src/bo_research/corruption/count_protocol.py` | `NoiseTape`, `CountEnv`, `AdversaryQA`, `AdversaryVA`; generator keyed by (instance, seed, t); RNG noise / attacker / policy tách stream. Lưu read-only view history/PREFIX; giữ semantic replay với env cũ. |
| `experiments/crkpe/run_manifest.py`, `analyze.py` | 1 row mỗi algorithm×instance×seed×scenario, \(T\) checkpoints lấy từ trace của cùng policy nếu phù hợp (schedule phụ thuộc T thì phải chạy riêng); khóa hash manifest. Shard merge reject trùng/thiếu keys. |
| `tests/crkpe/test_*.py`, `proofs/crkpe/ledger.md` | map T1–T5 sang S0–S14, peer verdict, điều kiện phạm vi, commit và test checksum. |

**Tính toán.** Prototype exact feature factor từ Gram K×K: \(O(K^3)\) setup; dùng Gram-space rank-one update \(O(|A|^2)\) hoặc Cholesky ở rank \(r\), benchmark cả peak memory và runtime. Không lưu matrix n×n ở horizon dài. Với unique design IDs \(j\), store counts \(n_j\), sums \(s_j\), \(d_j=\phi_j^\top V^{-1}h\): center \(=\sum_jd_js_j\), variance norm² \(=\sum_jn_jd_j^2\), top-C chọn \(|d_j|\) với **bội số \(n_j\)**. Signed chỉ cần C giá trị cực trị mỗi phía mỗi arm; dùng heaps khi C nhỏ hoặc kiểm tra brute-force ở T nhỏ. Không huấn luyện GPU cho phase cơ sở.

# 6. Smoke test matrix

Các ngưỡng dưới là acceptance test phần mềm/chứng minh, **không phải kết quả thực nghiệm**. S0–S10, S12–S14 phải PASS trước chạy blind; S11 chỉ là stress thống kê, không thay thế proof. Code test lỗi được phép fail có thông tin, không điều chỉnh tiêu chuẩn sau khi nhìn holdout.

| ID | Fixture và cách kiểm | PASS; nếu không FAIL |
|:--|:--|:--|
| S0 | Pin SHA, chạy `python -m pytest -p no:cacheprovider -q tests/test_finite_engine.py`; chạy script audit raw repo | 10/10 baseline unit test; tái lập các số fixture và lưu env; sai lệch giải thích trước khi chạy mới. |
| S1 | Identity, duplicate rows, low rank, \(K=2,4,6\); \(n=1,2,4,8\); \(C=0,1,2,5,16\) (cap toàn horizon hợp lệ); \(\lambda=1\) và >1 | Primal/dual means, logdet, leverage và bias identities sai số abs ≤ \(10^{-10}\) ở float64. |
| S2 | Exhaustive tất cả masks \(|S|\le C\), thay bằng endpoints ±L; đổi dấu contrast, thêm case \(|y|=L\), >L, ±Inf, NaN | Support-function khớp exhaustive ≤ \(10^{-10}\); signed không lớn hơn symmetric; NaN bị từ chối, cap tính đúng. |
| S3 | Dùng cùng begin-epoch state với mọi reward tape, kể cả RV corruption đang nhìn noise | Schedule/A-start/λ hash giống tuyệt đối; next block được phép khác nhau sau fit. |
| S4 | Value-adaptive top positive/negative latent noise; deterministic zero-noise trap; xen cực trị | Số thay thế ≤ actual budget pathwise; policy chỉ nhận y; baseline không tấn công phải có C_used=0. |
| S5 | Small-gram greedy so với brute score sau từng bước, repeated IDs, eigenvalues gần 0 | Variance không tăng quá \(10^{-10}\), logdet positive, \(nD\le2\log\det(I+K_n/\lambda)+10^{-10}\). |
| S6 | Finite exact-tie và known best, multiple seeds, C=0 và cap >0; \(T=1,2,3,7,8\) | Đúng số round; không loại sai optimal trên high-prob event đã dựng; không loại ở block chưa fit. |
| S7 | Check reward sign, scale B/σ, projected Cholesky vs direct solve; bộ \(\lambda(n,C)\) cho \(n,C\) sát nhau và \(C>n\) | Maximize đúng, \(1\le\lambda\le n\), C=0 ⇒ λ=1; bằng chứng không dựa vào matrix inverse tính trực tiếp. |
| S8 | Clone ADD regression: biết trước expected >0 ở fixture distribution bắt buộc; QA và VA modes tách | Không có ADD silent zero; nếu thiếu arg thì config error. Label adversary timing đúng trong output. |
| S9 | Replay same seed 2 lần & JSONL với fixed draws, kiểm case baseline có RNG calls khác nhau | Cross-policy có chung latent \(f,\varepsilon_t\) theo seed/round, không ép observation/attack matches; same policy pair có action checksum giống nhau. |
| S10 | Hai-arm F12 exact overwrite; một fixture where top scores signed strict; stage reached case | Tái lập lock-out FC[0] ở fixture đã pin; CR-KPE phải giải đúng deterministic golden fixture tại \(T=2048,C_{\mathrm{cap}}=3,B=1,\sigma=0,k=I\): cuối trace còn arm tối ưu duy nhất với values (1,0), 3 pulls đầu *của best arm* bị overwrite −1. Không giả định mọi corrupt seed ở 1k sẽ thoát. |
| S11 | Joint coverage Monte Carlo: 512 independent runs/profile trên tiny kernels; bao gồm C=0, QA, VA, positive cap misspec >actual; level δ=0,1 | Upper 95% Clopper–Pearson cho joint failure ≤0,15 ở từng profile gộp có predeclare; nếu fail, mở ledger lỗi riêng. Không đếm run chưa có epoch hoàn tất vào covered/no-failure. |
| S12 | Correctness của Gaussian coupling: tích phân \(\mathbb E p_{\mathrm{replace}}\) và \(q\) bằng quadrature; fixtures shift 0, .25σ, 1σ; stopped coupling tiny | TV lý thuyết \(2\Phi(|f|/2\sigma)-1\), quadrature lỗi ≤ \(10^{-8}\); cap pathwise; transcript có thể tách từ attempt C+1, không sớm hơn trong check có seed chung. |
| S13 | Scorer kiểm nghiệm coverage theo run/block/point vs pair, ties, null epochs, partial/missing shard | Null epoch=NA, số missing=0 trước phân tích, same replicate id ở mỗi cặp; metric optimum retention dùng full true optimal set. |
| S14 | Performance engine replay: bounded-prefix view vs legacy, strata \(T=2k,4k,8k\); profile exact vs optimized | Match trace từng row; memory < 2 GB ở K≤128, T≤50k; ratio \(t(8k)/t(4k)<3.2\) cho **overhead env riêng**, runtime budget thực đo và báo trước mở Wave 2. |

**Đã kiểm tra trong lần chuẩn bị spec:** có rerun unit test cũ và đối chiếu raw rows; kiểm tra đại số độc lập trên 540 tiny designs / 7.920 contrasts. Không có claim rằng S0–S14 của implementation mới đã chạy; không có kết quả regret CR-KPE.

# 7. Thiết kế thực nghiệm và cách đọc kết quả

## 7.1 Kịch bản, baseline và fairness

- Primary FREQ: \(C_{\mathrm{cap}}\) **cố định trong từng chế độ triển khai**, ví dụ cap 64, C_actual ∈ {0,8,64}; tách đường C_actual, cap và realised count. Chạy cap 8 và cap 0 như strata khác nếu đủ CPU; tuyệt đối không chọn cap theo clean/corrupted cell để kể một câu chuyện chung. C_actual > cap chỉ là out-of-contract stress, không đòi coverage.
- Các attacker: CLEAN; QA early lock-out/plateau-target; VA censor/noise-aware replacement tấn công hướng hoặc vùng tốt; random sparse extreme là sanity; ADD bỏ khỏi primary, chỉ dùng bảng riêng. Tất cả log budget requested, realised, thời điểm và clipping count. Không condition kết quả vào realised attack count vì là hậu quả của policy.
- Domain: K=2 independent arms (C0 fixture), finite Matérn ν∈{1.5,2.5} d∈{1,2} và SE diagnosis. Thêm rank/gap sweeps; iid noise chỉ cho theorem lower cross-check, nhiễu bounded/skewed subG cho upper stress; Matérn stress tách draws trong RKHS ball vs smooth functions không biết norm. Continuous-net proposition và d=2 random finite grid là hai claim khác. Giữ ít nhất 1 mini-family bên ngoài generator chính (ví dụ bảng HPO công khai có fixed evaluation table, hash và license); không gán theorem RKHS cho real-data surrogate.
- Core baseline: GP-UCB, FC[0] practical, RCGP-UCB/FC[cap] cùng cap, FRPE/FRPE-Med[cap], clipped MVR elimination λ=1, clipped exact greedy λ-schedule không signed, signed (full); RGP-PE/ADD-native ở bảng riêng hoặc **Clip+RGP-PE** đã chuyển đơn vị hợp lệ và ghi adapter. **Clip+K-CW-OFUL** cùng cap/feature factor là novelty control mạnh; không tự gọi K-CW-OFUL là code upstream nếu chỉ reimplement. Finite rank λ=1, weights \(w_t=\min(1,\alpha/\|\phi_t\|_{V^{-1}})\) là ứng viên control, kiểm phương pháp/confidence và cùng thông tin. Không dùng tuned baseline từ holdout.
- Mechanism: factorial clipping on/off (OFF chỉ stress sạch hoặc heuristic), λ=1/λ_n, symmetric/signed; chứng nhận vs forced exploration cùng schedule. Hybrid D24 dùng shadow certifier chung cadence, một nhánh mask on/off; nếu mask chưa từng bind thì trajectory phải khớp khi RNG và ingestion đối sánh. Thêm uniform/no-mask và variance/no-mask; tách ingestion của dữ liệu certifier khỏi chỉ tác động của mask.
- **Mức cap công khai không đồng nghĩa với cap chung fair ở các mô hình:** FC[0] được ghi heuristic không dùng cap; so claim cùng thông tin ưu tiên chính với baseline biết cap, heuristic báo riêng.
- Ngẫu nhiên hóa theo seed độc lập ở **instance**, không chỉ noise trên một function. Khóa chương trình, manifest, config và primary cells trước holdout. Pilot seeds 1000–1009; holdout ≥32 independent instances có hai noise replicates/instance, cluster bootstrap theo instance (không coi hai noise rep là độc lập nghiên cứu), hai kernel profile primary Matérn. Chỉ mở sau G2. Seed test fixture độc lập. Ghi mọi missing/failed, không drop seed lỗ.
- Chuẩn hóa \(r=R_T/(2BT)\) khi B có nghĩa; thực tế/HPO dùng range tập hữu hạn đã đăng ký. Báo paired difference về \(r\), ratio of aggregate sums, paired median của \(r_{\mathrm{ours}}-r_{\mathrm{base}}\), win/tie, CVaR90. Không dùng ratio per seed khi denominator 0; report raw rates. Paired bootstrap 10k resamples theo instance, fixed bootstrap seed 20261217, stratified theo family. D24 equivalence dùng CI kiểu TOST cho khoảng thực tiễn ±10% đã khóa và điều chỉnh multiplicity; CI chứa 1 chỉ là chưa đủ bằng chứng, không phải tương đương.
- Mọi primary aggregate đăng ký trước bằng averaging equal weights giữa cells và instances; comparisons sau có Holm ở mức 0,05; exploratory phụ ghi riêng. Tính CVaR theo worst 10% của phân phối mỗi policy, không cherry-pick trùng seed đuôi; với holdout 32 clusters CVaR mô tả, không dùng làm sole pass. Report censoring/lỗi/NA epoch, optimum retention, empirical joint coverage, first certificate time, bound/trivial ratio, wall time và width decomposition.

## 7.2 Frozen run matrix

| Gate | Jobs và chi phí CPU dự kiến (cần pilot) | PASS/FAIL |
|:--|:--|:--|
| **G0, Wave 0** | P00 audit SHA/legacy; P01 novelty; P02 spectral lemma; P03 lower review; P04 solver+tests; P05 protocol/metrics. P01–P03 song song. ≤12 CPU-h cho chạy kiểm tra; theory 3–5 ngày có review. | Paper-trail đủ và 2 review đối kháng độc lập cho T1–T4 (một có thể là reviewer người trước submission); S0–S10,12–14 pass. T3 a & T4 còn lỗ hổng lớn ⇒ HOLD không mở confirmatory. |
| **G1, Wave 1** | J10 pilot finite d=1 K=32 ν 1.5/2.5; cap 8/64 với C=0 và 8/64 hợp lệ, T∈{2k,10k,50k}; 10 seeds; J11 coverage phenotypes; J12 D24 mechanism; J13 scaling isolated. ≤40 CPU-h sau profile. | S11 pass; không leak cap; find regimes có bound < trivial và prospective test đủ lực; proof được cập nhật sau phản ví dụ. Nếu candidate chưa phân biệt được clipping-only, chạy hai variants hoặc thiết lập bổ sung theo Phụ lục C. Chỉ dừng claim nếu proof-level novelty cũng không còn. |
| **G2, freeze** | J20 preregister template → SHA256 manifest, config, source, public baseline parameters, selected profile, Python/BLAS/build versions. Kiểm runtime d=2 và estimate chi phí; tránh set threshold dựa trên holdout. | Freeze được review, ít nhất một family primary có tín hiệu về cơ chế qua ablation; không sửa gate sau khi mở holdout. Nếu budget vượt 100 CPU-h cho Wave 2, giảm cells explorative trước, không giảm primary để chạy cho có. |
| **G3, Wave 2** | J21 primary d=1,K=32,T=50k, ν 1.5/2.5, cap 64; C_actual 0/8/64; contaminated cells QA targeted & VA, 32+ independent instances/profile; J22 d=2,K=64 và held-out function family ở T pilot feasible; J23 2e5/5e5 historical matched replication ở 2 cấu hình quyết định nếu runtime cho phép. ≤100 CPU-h mục tiêu, không bắt buộc GPU. | (i) Upper simultaneous 95% confidence bound của paired chênh \(r\) ở clean ≤0,02 so với clipped MVR λ=1 cùng cap; (ii) trên primary contaminated aggregate, lower 95% cho giảm \(r\) so với FRPE-Med[cap] >0 và point relative reduction ≥20%; (iii) so với Clip+K-CW-OFUL và λ=1 clipped design, upper bound của paired chênh \(r\) ≤0,02; (iv) VA/report coverage không vi phạm S11 và ít nhất một ablation xác nhận giảm **certified width** mà không làm mất coverage. Hai primary kernels báo riêng; nếu một kernel đảo dấu đáng kể (lower CI của regret increase >0,02) thì không claim tổng quát. |
| **G4, write** | W30 rerun script reproducibility từ clean checkout; W31 paper/appendix/red-team; W32 OpenReview/anonymization checklist của venue khi kỳ tương ứng công bố. | SHA, artifact checklist, proof review, limitation, negative results. Người khác chạy lại S0–S14; tái tạo bảng chính từ raw. Không thay “user research goal” thành tỷ lệ acceptance. |

Ngưỡng G3 là **bar thực dụng mục tiêu**, không là pháp luật suy luận. Nếu G0/T3/T4 pass, novelty có thật nhưng G3 không pass, có thể viết **theory-led report** với negative practical result và scope hẹp, không kể như thắng ứng dụng. Nếu G0 fail, không dùng G3 làm lý do submit minimax. **Trong ba tuần:** tuần 1 proof+novelty+smoke, tuần 2 pilot/freeze, tuần 3 blind+viết; đẩy job phụ thuộc >70% sang wave kế tiếp thay vì bật chạy hàng loạt.

# 8. Handoff, tuyên bố được phép và tiêu chuẩn SUBMIT

**Agent entry:** checkout pin ở §1 trong workspace viết được, mở spec tại §3 → §6 → §7. Nếu có sai lệch scope, viết `DEVIATIONS.md` trước khi chạy, không tự redefine model, noise protocol, metric, cap hoặc holdout. Chỉ commit theo phase vào nhánh nghiên cứu, không sửa main. Chạy Kaggle cho shard dài theo Phụ lục C khi cần. Không gửi cho venue khi chỉ được giao triển khai nội bộ. Ví dụ các lệnh dùng **sau khi Agent tạo đúng file**:
```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m pytest -q tests/crkpe
python experiments/crkpe/run_manifest.py --manifest configs/crkpe/wave1.json --validate
python experiments/crkpe/run_manifest.py --manifest configs/crkpe/wave1.json --out runs/wave1
python experiments/crkpe/analyze.py --manifest configs/crkpe/wave1.json --input runs/wave1
```

Deliverable tối thiểu mỗi job: `config.json`, code SHA và manifest SHA256, `raw.jsonl` (run/timing per trace), `metrics.csv`, `verdict.json` và `DEVIATIONS.md` nếu có. Verdict nghiên cứu theo Phụ lục C và OPERATING_RULES.md; không gộp lỗi hạ tầng với kết quả âm. Báo failed/NA separately; in CI plot cả raw. Input convention dùng Gaussian cụ thể cho theorem lower, không lấy kết quả lower Monte Carlo làm chứng minh.

**Claim sẵn để nói:** “Khoảng trống đề xuất là matched minimax trong mô hình số lần thay thế, với clean Gaussian lower và learner randomized; repo hiện có tín hiệu chống lock-out nhưng clean trade-off lớn.”  
**Claim chưa được phép:** “Đầu tiên”, “đã chứng minh bởi cộng đồng”, “đã thắng ba baseline”, “chạy được continuous ở d=10”, “minimax với mọi adversary”, “90% NeurIPS”.  
**SUBMIT:** (1) novelty ledger không có prior trùng theo giả định; (2) reviewer vô hiệu được các phản ví dụ, signed proof/upper-lower cùng mô hình; (3) báo kết quả blind, đúng phạm vi và rõ hạn chế; (4) repro từ người khác; (5) toàn bộ proof/code/figures có provenance, phân biệt sáng tạo, chứng minh và quan sát. Nếu một gate quan trọng không đạt: HOLD, thu hẹp claim hoặc dừng, không nâng lời quảng bá.


# Phụ lục A. Bổ sung lý thuyết sau phản biện

## A1. T3a: cận phổ λ đồng đều (đã đối chiếu nguồn)

[Janz, Akhavan & Tsybakov, preprint 2026, Corollary 7](https://arxiv.org/pdf/2608.24450) cho đúng cận \(\gamma_n(\lambda)\lesssim(n/\lambda)^a\) trên cube với kernel Matérn, mọi n và λ dương; đối chiếu hệ số \(1/2\) và chuẩn hoá kernel với định nghĩa trong spec. Đây là **prior art, không nhận novelty**. Có thể cite trực tiếp; đường chứng minh sau là cross-check độc lập cần phản biện:

1. Trong \(L^2(p)\) với phổ Matérn \(p(\omega)\asymp(c+\|\omega\|^2)^{-(\nu+d/2)}\), chọn \(R\ge1\), phân cube thành \(O(R^d)\) ô cạnh \(\asymp 1/R\). Với mỗi tâm z lấy span của \(\mathbf1_{\|\omega\|\le R}e^{i\omega z}\omega^\alpha\), \(|\alpha|<b\) với số nguyên \(b>\nu\). Nếu chứng minh trong không gian thực, dùng hai phần thực/ảo; rank chỉ đổi hằng số.
2. Trên từng ô, xấp xỉ \(e^{i\omega x}\) bằng Taylor bậc b−1 quanh z. Squared projection error đồng đều ≤ hằng số nhân
\[
R^{-2b}\int_{\|\omega\|\le R}\|\omega\|^{2b}p(\omega)d\omega
+\int_{\|\omega\|>R}p(\omega)d\omega
\lesssim R^{-2\nu}.
\]
Đây là phép tích phân radial, dùng \(b>\nu\) để tránh log tại biên.
3. Orthogonal projection cho Gram PSD split, rank \(O(R^d)\), trace residual ≤ \(cnR^{-2\nu}\). Ky Fan ⇒ tail sum của eigenvalues Gram ≤ trace residual tại rank đó. Đặt \(R\asymp j^{1/d}\) với rank ≤ j/2; ít nhất j/2 hạng trong tail ≥ \(\mu_j\). Suy ra \(\mu_j\lesssim n j^{-1-2\nu/d}\), kể cả repeated designs; j nhỏ dùng trace ≤ n.
4. \(\sum_{j\ge1}\log[1+c(n/\lambda)j^{-1/a}]\le\int_0^\infty\log[1+c(n/\lambda)x^{-1/a}]dx=O((n/\lambda)^a)\) bởi biến đổi tỷ lệ, hội tụ vì \(a<1\).

[Kang, Hsieh & Lee, NeurIPS 2023, Thm. 4.1–4.2](https://proceedings.neurips.cc/paper_files/paper/2023/file/238f3b98bbe998b4f2234443907fe663-Paper-Conference.pdf) đã có exponents tương ứng cho strong ADD trong Lipschitz setting. Với Matérn \(0<\nu<1\), canonical metric Hölder có thể cho cùng số mũ sau chuyển bound bằng clipping/rescaling (kiểm cấu trúc điều kiện nhiễu và mô hình của theorem trước khi tuyên bố reduction chính thức). **Trọng tâm novelty gắn với \(\nu>1\)**, nơi metric Lipschitz bậc một không tự khai thác smoothness bậc cao, và kiểm tra đúng luật FREQ-VA. Đối chiếu thêm [Ma & Scarlett, preprint 2026](https://arxiv.org/abs/2610.11082) ở vòng novelty với điều kiện kernel/noise của clean lower.

## A2. T6, nhánh tiềm năng: không biết cap vẫn có clean–robust frontier

**Chỉ nghiên cứu sau khi T1–T4 đứng vững.** Không thay đổi flagship, không cấp thêm GPU. Đây là ứng viên stronger paper: trước đó negative result chỉ loại khả năng có mọi rate oracle đồng thời. Đặt \(p=(\nu+d)/(2\nu+d)\), \(\kappa=\nu/d\); người dùng chọn **clean regret target** \(r\in[T^p,T]\), không cung cấp cap. Trong epoch n, chọn trước
\[
c_n=\min(n,\lfloor r(r/n)^{1/\kappa}\rfloor),\quad
m_n=\max(1,(n/r)^{2+1/\kappa}),\quad \lambda_n=n/m_n.
\]
Do \(r\ge T^p\), \(m_n\le n\). Với \(n<r\), dùng regret trivial cho prefix nhỏ. Với \(n\ge r\), T1–T3 cho width \(O_{\log}(r/n)\) trong mọi epoch có số thay thế ≤ \(c_n\). Đến \(n_* = r(r/C)^\kappa\) (C≥1), mọi epoch đầy đủ trước cutoff còn valid; nếu hết horizon trước \(n_*\) thì giữ clean rate. Sau cutoff luôn chơi từ một **tập con của tập đã chứng nhận ở epoch an toàn cuối**. Cấm reset/revive; nếu loại hết trong epoch không valid, giữ A cũ và gắn flag. Kể cả không giữ optimum sau cutoff, mọi arm trong tập con vẫn có gap bị chặn từ phase valid. Từ đó
\[
\mathbb E R_T \lesssim_{\log} r+T\min\{1,(C/r)^\kappa\}
\]
với \(C=0\) đọc hạng thứ hai bằng 0 (đổi δ để đưa về expected). Giới hạn toàn cục \(2BT\).

**Lower candidate.** Nếu policy có expected clean regret ≤ r trên cả lớp, xét \(f_0\) có một bump cao \(\epsilon\), và các \(f_j=f_0+2\epsilon g_j\) ở các supports khác, co biên độ để cả hai bump nằm trong RKHS ball. Dưới \(f_0\), mỗi lượt vào union hỗ trợ thay thế mất \(\epsilon\), nên visits trung bình/alternative ≤ \(\min(T,r/\epsilon)/M\). Coupling \(f_j\to f_0\) bằng phản xạ Gaussian ⇒ số replacement cần dùng trung bình \(\lesssim r/(\sigma M)\). Dùng Markov cho cả visits và edits, cắt tại C và loss ngoài support mới ≥ \(\epsilon\); lấy \(\epsilon\asymp\min\{1,(\sigma C/r)^\kappa\}\) với hằng small-enough cho \(M\ge16\), suy ra lower \(\Omega(T\epsilon)\). Phải kết hợp floor clean và floor known-C của T4. Khi \(r=T^p\), upper/lower khớp tới logs trong toàn miền C. Với \(r\) lớn hơn, **không** tuyên bố frontier universal khớp ở small-C floor; nêu ngưỡng \(T(C/r)^\kappa\ge r\) (và cắt trivial). Không dùng bound này để khẳng định cap-estimation từ observed anomalies.

T6 paper gate riêng: hai chứng minh bằng filtration rõ ràng, conservative behavior được minh họa, đối chiếu unknown-budget strong ADD và multi-layer strong GP bandits. Ghi formal class, lower quantification theo clean constraint, và ngày novelty audit. Nếu fail thì bỏ T6 không ảnh hưởng T1–T4.

## A3. Gaussian coupling đặc biệt đơn giản để test

Nếu \(z\sim N(\mu,\sigma^2)\) và tham chiếu \(N(\mu_0,\sigma^2)\), giữ z với xác suất \(\min(1,q(z)/p(z))\). Nếu không giữ, đặt \(z'=\mu+\mu_0-z\). Phản xạ đổi chỗ hai mật độ nên đẩy \((p-q)_+\) thành \((q-p)_+\) với Jacobian tuyệt đối 1. Điều này tránh rejection sampling. Có thể mở rộng thành phép giảm từ adaptive additive *causal shift* có tổng biên độ pathwise ≤ D sang FREQ-VA với cap: suất edit conditional ≤ \(|b_t|/(\sigma\sqrt{2\pi})\); \(\mathbb P(N>C)\le D/(\sigma\sqrt{2\pi}(C+1))\) bằng Markov trên transcript lý tưởng. Đừng gọi đây là containment trực tiếp giữa ADD và FREQ, hoặc chuyển sang QA không thấy z.

## A4. Diagnostic không cần long-horizon

\(\lambda=1\) khi \(C_{\mathrm{cap}}\le n^{(1-a)/2}\); với d=1, ν=1,5, cap 64 saturates tại n≥65.536. Một grid cap cố định và K nhỏ không kiểm định được cơ chế chuyển regime. Thêm **J13b**: n=256,1.024,4.096,16.384,65.536; \(C_{\mathrm{cap}}=\lfloor s n^{(1-a)/2}\rfloor\) cho \(s\le1\), ceil cho \(s=4\), K tăng hoặc mesh đã công bố; khởi đầu không chạy full expensive sweep nếu profiling fail. Log n, K, rank, λ, logdet, D, width, fraction clipped, điều kiện nontrivial. PASS cơ chế: λ=1 ở nhánh thấp, >1 ở nhánh cao, bound và logdet trong tolerances đã nêu. Fit empirical slope chỉ mô tả, không suy bound Matérn asymptotic từ một finite grid.

# Phụ lục B. Bằng chứng mới kèm gói bàn giao

- **Rerun cũ** tại SHA pin: Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3; khác phiên bản mô tả của repo. Tái lập 10/10 engine tests (một warning thư viện). Ba script audit xác nhận 30 graded cases: 15 PASS, 5 INCONCLUSIVE, 3 PARTIAL, 4 WEAK-NEG, 3 SETUP-DEPENDENT. Các ratio lịch sử là phân tích lại raw CSV, không phải simulator rerun toàn bộ. F0 ADD đối với FRPE có 0 corruption ở cả 40 rows, không dùng làm bằng chứng robustness ADD. F19 lần này phát hiện 6/10 seed ở một cell d=2 có rc=5 active set cuối vẫn đủ 64 arm, tức mask không bao giờ loại; 4/6 seed thắng FC[0]. Đây là counterexample cho “mask là điều kiện cần để thắng”, không là causal estimate (chọn hậu nghiệm).
- **Rerun triển khai**: F11/F15 RBF K=32, d=1, T=10.000, σ=0,25, B=1,5, actual C=0, paired seed 0–9, cùng layout. Tổng 70 runs: 30 legacy matches sai số tối đa \(1,14\times10^{-13}\), 40 rows cap dương mới.

| Policy | Public cap 0 | Public cap 8 | Public cap 64 |
|:--|--:|--:|--:|
| FC[0], không dùng cap | 92,54 | — | — |
| FRPE-Med | 893,15 | 2.764,64 | 5.158,37 |
| HYB rc=5 | 292,90 | 673,35 | 614,22 |

Đơn vị: mean cumulative regret, không phải accuracy. Cap 64 là khoảng **55,7× FC[0]** ở FRPE-Med, một chẩn đoán về clean penalty trong một kịch bản, không phải kết quả khái quát. File nguồn và CSV có trong thư mục evidence; tái lập bằng `python /path/to/evidence/bo_f11_fixedcap_0ce5c21f.py` từ repo pin, theo README trong ZIP.

- **Oracle checks độc lập** (không phải benchmark CR-KPE hoàn chỉnh): 540 tiny designs, 7.920 contrasts, 236.016 (contrast,mask) và 472.032 extreme replacements; không vi phạm inequality kiểm trong tolerance \(10^{-10}\). Signed upper nhỏ hơn symmetric trong 5.017/7.920 contrasts random-clipped. Gaussian reflection check 1,4 triệu draws: sai số edit-rate tối đa 0,002461; sai số CDF grid tối đa 0,003474, dưới tolerance kiểm 0,006. Những check này xác nhận phép toán và cài đặt mẫu, không chứng minh regret.


# Phụ lục C. Operating Rules áp dụng cho lần chạy tiếp theo

Đọc `OPERATING_RULES.md` trước khi làm. Giữ các ngưỡng PASS đã đăng ký ở §7 và báo trung thực mọi miss; **miss không mặc định là FAIL**.

- **PASS:** đạt tiêu chí đã khóa. **PARTIAL:** đạt một phần hoặc vài regime. **WEAK-NEG → VARIANTS:** kết quả hơi xấu hoặc CI chưa đủ rõ; mở rộng thiết lập và thử ít nhất 2 biến thể đã ghi tiêu chí trước. **SETUP-DEPENDENT:** tái lập có lợi ở regime A nhưng không ở B, báo rõ điều kiện. **INCONCLUSIVE/BLOCKED:** chưa đủ dữ liệu hoặc có lỗi khiến kết luận không hợp lệ, không đồng nhất với nghiên cứu thất bại.
- Chỉ gắn **FAIL cho một hướng nghiên cứu** nếu đồng thời: tỷ số regret ≥2 và CI loại 1 trong **mọi** regime đã nhắm; ít nhất 2 biến thể/thiết lập hợp lệ cũng thất bại; audit xác nhận không có lỗi (tính tay tái lập một row, kiểm confidence/validity counters, so policy và baseline trên cùng seeds/environments/semantics corruption, đọc core update/elimination từng dòng). Với baseline regret bằng 0 dùng chênh đã đăng ký và không suy tỷ số. Sai smoke test là **lỗi kỹ thuật cần sửa**, không phải verdict nghiên cứu. Mọi status ghi `status_note` và ngưỡng frozen ban đầu.
- **Hai biến thể nếu WEAK-NEG:** V-A signed contrast chỉ dựa trên lịch cố định, cùng clip và λ; PASS width trung vị giảm ≥15% ở ít nhất một trong hai Matérn profiles mà không giảm joint coverage ngoài tolerance S11. V-B clip theo khoảng chứng nhận từ block trước (fallback global clip nếu thiếu interval hữu hạn); kiểm proof induction và union budget trước; PASS noninferiority coverage và giảm paired clean penalty \(r\) ≥0,01 ở ít nhất một cap dương. Nếu vấn đề chủ yếu từ λ, thêm V-C soft \(\lambda=\sqrt{\lambda_n}\) và công bố không dùng theorem tốc độ của λ chuẩn cho variant; chẩn đoán S1–S14, G3 threshold vẫn giữ. Mở rộng cap/horizon/kernel **có lý do**, không dùng holdout đã mở làm xác nhận mới.
- **Không benchmark lại bảng đã có**: legacy unit/rerun đã ghi ở Phụ lục B, giữ CSV/hash làm nguồn. F12 chỉ dùng row fixture đã lưu và một test golden mới có khác biệt; F16/F18/F19 phân tích lại raw. Re-run full chỉ khi thực sự đổi cap công khai/attacker/timing, chữa lỗi đã ghi hoặc cần blind seed độc lập. F0 ADD invalid là ngoại lệ được sửa rồi chạy một fixture nhỏ, không mở lại toàn grid. Từng wave dùng exact float64 Cholesky, paired RNG, single-thread BLAS mỗi process; local CPU cho smoke và short profiles, Kaggle CPU cho shard dài nếu cần; GPU chỉ khi profile chứng minh lợi ích và đồng chi phí benchmark. Nếu queued quá 10 phút theo nội quy thì cancel đúng job rồi re-push; log job ID/manifest, không push trùng khi trạng thái chưa rõ.
- Tiến độ hiển thị %; báo gọn trạng thái và số test khi xong phần lớn, log chi tiết vào `results/` và `reports/`. Chuẩn bị wave kế tiếp tự động khi dependency đã PASS, giữ nhánh nối tiếp nếu score còn yếu. Chỉ hỏi khi không giải quyết được môi trường hoặc tài nguyên bổ sung thực sự giúp chạy nhanh hơn. Commit kết quả/manifest theo phase lên nhánh nghiên cứu được chỉ định, không sửa `main` hoặc upstream RCGP. Không ghi credential vào repo, artifact hoặc output. Không chạy benchmark mới chỉ để lấp đủ slot.

