# BAYESIAN OPTIMIZATION — RESEARCH EXECUTION SPECIFICATION v2.0

**Repository:** https://github.com/lhaochen118-ship-it/BayesianOptimization  
**Research branch:** `claude/dazzling-hawking-e8usvk`  
**External RCGP pin recorded in repo:** `68bd978dfe4de28aed02184efc64ea343cfa9afc`  
**Date:** 15 December 2026

## Executive decision

Không tiếp tục phát triển nguyên trạng ba nhánh cũ MS-FRCGP, DPD-HP-RCGP-TS và Gibbs-RCGP. Các nhánh đó đã có kết quả STOP trong Spec v2. Hướng mới được ưu tiên:

> **FRPE-RCGP — Frequency-Robust Phased Elimination with Robust Conjugate Gaussian Processes.**

Ý tưởng: kết hợp (i) P-IMQ pseudo-likelihood của RCGP để giới hạn ảnh hưởng của corruption magnitude không bị chặn, với (ii) rare switching và repeated-action aggregation của RGP-PE để giảm ảnh hưởng của corruption nằm bên trong P-IMQ plateau.

Đóng góp toán học cần chứng minh trước khi code thuật toán lớn là **Replication-Dilution Lemma**:
\[
\frac{|\bar c_x|}{\sqrt{\bar v_x}}
\le Z_{\rm rep}\frac{C_x}{\sqrt{n_x}}.
\]
Đây là theorem target mới, chưa được chứng minh độc lập hoặc kiểm chứng trong repo. Agent phải chứng minh từng bước; không được coi đây là kết quả đã có.

## Main research claim — chỉ là mục tiêu

Với corruption model FREQ (tối đa C lượt bị corrupt, magnitude tùy ý), mục tiêu:
\[
R_T \le \widetilde O\left(\sqrt{T\gamma_T}
+Z_{\rm rep}C\,G(\gamma_T)\right).
\]
- Mục tiêu mạnh: \(G(\gamma_T)=\gamma_T\).
- Fallback: \(G(\gamma_T)=\gamma_T^{3/2}\).
- \(Z_{\rm rep}\) được tính từ P-IMQ constants, không phụ thuộc magnitude thực tế.

Không được ghi một trong hai bound trên như theorem đã chứng minh trước khi hoàn tất proof của phase aggregation. Nếu bound thực tế khác, phải báo cáo đúng bound thực tế.

## Thứ tự ưu tiên

1. Wave 0: đọc prior art, xác minh mô hình và proof feasibility.
2. Wave 1: chứng minh P-IMQ constants và Replication-Dilution Lemma.
3. Wave 2: chứng minh epoch-wise robust confidence và regret aggregation.
4. Wave 3: implement finite-arm FRPE-RCGP, chạy smoke tests.
5. Wave 4: screening và confirmation trên benchmark.
6. Wave 5: budget-free cap corollary.
7. Chỉ sau khi main theorem PASS mới xem xét multi-cap/MABO adaptation.

## Package contents

- `00_REPO_AUDIT.md`: audit repository và kết quả đã có.
- `01_RESEARCH_DIRECTION.md`: hướng nghiên cứu và novelty boundary.
- `02_THEORETICAL_MODEL.md`: formal setup, P-IMQ constants, lemma mới.
- `03_FRPE_RCGP_ALGORITHM.md`: pseudocode chi tiết.
- `04_PROOF_OBLIGATIONS.md`: theorem/lemma, proof skeleton, dependency DAG.
- `05_EXPERIMENT_EXECUTION_PLAN.md`: smoke tests, configs, gates, PASS/FAIL.
- `06_IMPLEMENTATION_CONTRACT.md`: module tree, interfaces, reuse map.
- `07_MABO_EXTENSION.md`: nhánh mở rộng budget adaptation, chỉ làm sau main theorem.
- `08_PRIOR_ART_AND_REFERENCES.md`: prior-art matrix và nguồn cần đọc.
- `THEOREM_REGISTER.csv`, `EXPERIMENT_MATRIX.csv`, `RUN_ORDER.yaml`, `STATUS_TEMPLATE.json`.
- `BO_FRPE_RCGP_Research_Execution_Spec_v2.pdf`.

## Evidence boundary

Package này là **specification**, không phải kết quả nghiên cứu đã hoàn thành. Không có thực nghiệm FRPE-RCGP mới được tuyên bố là đã chạy. Các kết quả cũ được ghi trong `00_REPO_AUDIT.md`; không được gộp chúng vào kết quả của thuật toán mới.

## Definition of Done

Chỉ xem là paper-ready khi theorem đúng và được audit độc lập; assumptions khớp adversary và implementation; không oracle leakage; baseline được reproduce; test xác nhận dùng paired seeds và confidence intervals; kết quả lặp lại trên nhiều objective family; negative results được báo cáo đầy đủ.

Không có cam kết xác suất accept NeurIPS. Mục tiêu là tạo đóng góp đủ mới, đủ đúng và đủ thuyết phục để cạnh tranh ở main track.
