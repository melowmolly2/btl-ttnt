# Cẩm nang Thuyết trình, Demo & Vấn đáp Code (BTL Trí Tuệ Nhân Tạo)

> **Tài liệu ôn tập dành cho:** Phạm Thiên Minh & Lục Gia Bảo (UET-VNU)  
> **Mục tiêu:** Nắm trọn quy trình buổi bảo vệ (~10–15 phút), các hạng mục giảng viên sẽ kiểm tra trực tiếp trên máy, cùng trọn bộ **33 câu hỏi vấn đáp** lý thuyết, số liệu thực nghiệm và đọc/sửa code tại chỗ.

---

## Phần 1: Một buổi thuyết trình & kiểm tra BTL thông thường diễn ra thế nào?

Một lượt bảo vệ nhóm (10–15 phút) thường gồm **3 chặng nối tiếp nhau**:

### Chặng 1: Trình bày Slide (4–5 phút)
Mở sẵn `slides/slides.pdf` ở chế độ toàn màn hình. Chia nhau nói ngắn gọn theo mạch:
1. **Minh / Bảo (Slide 1–4, ~1 phút):** Giới thiệu đề tài, phân chia công việc thành viên, 3 miền bài toán (`3×3` kiểm chứng lý thuyết → `15×15` thử thách thực tế → `Cờ Tướng 10×9` mở rộng bonus) và 7 câu hỏi nghiên cứu `RQ1–RQ7`.
2. **Slide 5–10 (~1.5–2 phút):** Nói lướt công thức cốt lõi — không đọc lại chữ trên slide:
   - Minimax + cắt tỉa Alpha-Beta ($\alpha \ge \beta$), lọc bán kính `radius = 2`, bảng trọng số phi tuyến `evaluate()`.
   - 4 pha MCTS-UCT, chứng minh Hoeffding cho công thức UCT, lý do chọn nước theo `N` (kèm tie-break `(N, W)`).
   - Các phần bonus: Rollout Heuristic, 4 biến thể UCT + Progressive Bias, và Cờ Tướng (`perft`, `Engine AI` vs `MCTS`).
3. **Slide 11–16 (~1.5–2 phút):** Chốt các con số ấn tượng nhất:
   - Giảm nút: `-71,8%` (`3×3`), `-88,0%` (`15×15`), `-81,8%` (`Cờ Tướng AB`) và **`-92,4%`** (`Engine AI`).
   - Không thua trên `3×3`: **0/50 ván thua** trước `AB d=9` từ `≥ 1000` iters (tới `5000`).
   - Progressive Bias trên `15×15`: nhảy vọt **`52,0% → 98,0%`** ở `150` iters.
   - Cờ Tướng: MCTS thắng `90–100%` trước Random, nhưng đối đầu trực tiếp `Engine AI d=3` thắng `AB d=2` **50–0**, còn `MCTS 100` thua `AB d=2` **1–49** → rút ra bài học rõ ràng.

### Chặng 2: Demo chạy trực tiếp (2–3 phút)
Mở terminal trước để gõ lệnh 1 giây là lên, demo đúng **3 màn ngắn gọn**:
1. **Demo 1 — Tic-Tac-Toe 15×15 (`python ui.py`):**
   - Chọn `Cờ Caro / Tic-Tac-Toe`, `X = Human`, `O = MCTS (iters=500, c=1.414, Heuristic=ON, UCT=progressive_bias)`.
   - Đánh 2–3 nước để thầy cô thấy bảng **O Stats** in ra **Top-3 nước đi (`Move`, `N`, `W/N`)** ngay trên UI.
2. **Demo 2 — Cờ Tướng (`⚙ Cài đặt` → chọn `Cờ Tướng (Xiangqi)`):**
   - Chọn `Đỏ = Human`, `Đen = Engine AI (Vừa)` (hoặc cho `Engine AI` đấu `Alpha-Beta d=2` vài nước đầu).
   - Click 1 quân Pháo/Mã để hiện các chấm xanh nước đi hợp lệ, đi 1 nước để thấy máy phản hồi kèm `Sâu / Thời gian / Điểm / Nodes`, thử nút **Chữ Hán** và **Đi lại**.
3. **Demo 3 — Chạy kiểm thử tự động (`python tests/test_ttt.py` và `python tests/test_xiangqi.py`):**
   - Cho thầy cô thấy toàn bộ **20/20 test** (kể cả `perft` 1–3) pass chỉ trong vài giây.

### Chặng 3: Vấn đáp & Kiểm tra code (5–7 phút)
- Giảng viên thường hỏi luân phiên **cả hai thành viên** (không để 1 bạn gánh hết).
- Có thể mở VS Code vào một file bất kỳ (ví dụ `src/mcts/mcts.py`, `src/mcts/node.py`, `src/xiangqi/engine.py`) và hỏi: *"Đoạn này chạy thế nào? Vì sao lại viết `1.0 - current_result`? Nếu thầy bảo sửa chỗ X thì sửa ở đâu?"*.

---

## Phần 2: Giảng viên thường kiểm tra những gì?

1. **Tính tự làm & mức độ hiểu code:** Thầy cô sẽ chỉ ngẫu nhiên một hàm trong `src/` (đặc biệt là `src/mcts/mcts.py`, `src/utils/evaluate.py` và `src/xiangqi/engine.py`) bắt giải thích từng dòng.
2. **Tính khớp số liệu giữa Report ↔ JSON ↔ Code:** Mở ngẫu nhiên `experiments/results/*.json` so xem số liệu trong bảng IEEE (`report.pdf`) có đúng là số liệu chạy ra từ code thật hay không.
3. **Logic toán học & cài đặt thuật toán:**
   - Có bị nhầm dấu góc nhìn (`MAX/MIN`, `1 - r`) khi backprop hoặc chấm điểm `evaluate` không?
   - Phần thưởng MCTS có nằm trong `[0, 1]` đúng giả thiết UCB1 không?
   - Số liệu `nodes_visited` có bị reset sai chỗ hay đếm thiếu nút không?
4. **Phân công đóng góp trong nhóm:** Hỏi xem Minh làm phần nào, Bảo làm phần nào, hai bạn ghép code với nhau như thế nào (lý do `cotuong/` của Bảo được tích hợp vào `src/xiangqi/` và `ui.py`).
5. **Khả năng sửa nóng (Live coding nhỏ):** Yêu cầu đổi 1 tham số, tắt 1 tính năng (tắt cắt tỉa, đổi chọn nước từ `N` sang `W/N`, tắt Quiescence) rồi chạy lại xem kết quả thay đổi ra sao.

---

## Phần 3: Bộ câu hỏi vấn đáp & Đáp án chi tiết

### Nhóm A: Minimax, Alpha-Beta & Hàm lượng giá

**Câu 1: Alpha-Beta có làm thay đổi kết quả nước đi so với Minimax thuần không? Vì sao?**
- **Trả lời:** **Không bao giờ thay đổi** (cho ra cùng một giá trị minimax ở gốc, chỉ khác khi có nhiều nước bằng điểm nhau). Alpha-Beta chỉ cắt bỏ các nhánh mà giá trị của nó chắc chắn không ảnh hưởng đến quyết định của cha vì đã thỏa mãn điều kiện $\alpha \ge \beta$ (`src/minimax/alpha_beta.py`, dòng 60 và 70). Nhóm đã kiểm chứng điều này trong `tests/test_ttt.py` (`test_minimax_equals_alphabeta_and_prunes`).

**Câu 2: Trong `alpha_beta.py`, điều kiện `alpha >= beta` ở tầng MAX khác gì tầng MIN?**
- **Trả lời:**
  - Ở tầng **MAX** (`is_maximizing=True`, dòng 53–62): MAX cập nhật `alpha = max(alpha, value)`. Nếu `alpha >= beta`, nghĩa là MAX đã tìm được nước tốt ít nhất bằng `alpha`, mà tầng **MIN ở phía trên** đã có lựa chọn khác ép điểm xuống $\le \beta \le \alpha$ rồi → MIN trên kia sẽ không bao giờ cho đi vào nhánh này → **cắt tỉa beta (beta cutoff)**.
  - Ở tầng **MIN** (`is_maximizing=False`, dòng 63–72): MIN cập nhật `beta = min(beta, value)`. Nếu `alpha >= beta`, nghĩa là MIN tìm được nước ép điểm xuống $\le \beta$ thấp hơn mức `alpha` mà MAX ở trên đã nắm chắc → MAX sẽ không chọn nhánh này → **cắt tỉa alpha (alpha cutoff)**.

**Câu 3: Độ phức tạp thời gian của Minimax và Alpha-Beta là bao nhiêu?**
- **Trả lời:** Minimax duyệt toàn bộ cây đến độ sâu $d$: $\mathcal{O}(b^d)$ với $b$ là hệ số phân nhánh. Alpha-Beta trong trường hợp xấu nhất (thứ tự nước tệ nhất) vẫn là $\mathcal{O}(b^d)$, nhưng nếu sắp xếp nước đi tốt nhất trước thì giảm xuống $\mathcal{O}(b^{d/2})$ — tức cùng quỹ thời gian, Alpha-Beta nhìn sâu được **gấp đôi** Minimax. Thực nghiệm: giảm `71,8%` ở `3×3` (d=4), `88,0%` ở `15×15` (d=3) và `81,8%` ở Cờ Tướng (d=3).

**Câu 4: Tại sao `Board.get_legal_moves()` trên `15×15` lại lọc `radius = 2` mà không phải `radius = 1` hay xét cả 225 ô?**
- **Trả lời:** Xem `src/game/board.py` (dòng 38–56):
  - Nếu xét cả 225 ô thì $b \approx 200$, chỉ tới độ sâu 4 đã có $200^4 = 1{,}6 \times 10^9$ trạng thái.
  - Nếu chỉ lấy `radius = 1` thì bỏ sót các nước tấn công/chặn cách 1 ô trống rất phổ biến trong cờ caro như `_ O _ O _`.
  - Chọn khoảng cách Chebyshev `radius = 2` (vùng $5 \times 5$ quanh quân đã đặt) giữ lại được các bẫy cách ô mà vẫn giảm $b$ xuống còn khoảng `20–40` ô (khi bàn trống ép đánh tâm `(7, 7)` để loại đối xứng vô ích).

**Câu 5: Tại sao bảng điểm trong `src/utils/evaluate.py` lại tăng theo cấp số nhân (100 → 2.000 → 50.000) và chuỗi mở 2 đầu gấp 10 lần mở 1 đầu?**
- **Trả lời:** Xem `src/utils/evaluate.py` (dòng 20–31):
  - Nếu dùng thang điểm tuyến tính, AI có thể ham ghép 3 chuỗi `2` rời rạc để lấy tổng điểm cao hơn việc chặn 1 chuỗi `4` sắp thắng của đối thủ → thua ngay lượt sau. Thang điểm phi tuyến ép AI ưu tiên tạo/chặn đe dọa bậc cao trước.
  - Mở 2 đầu gấp `10×` mở 1 đầu (vd `(4, 2) = 50.000` vs `(4, 1) = 5.000`) vì chuỗi 4 mở 2 đầu không thể bị chặn cả hai phía trong cùng 1 lượt, gần như thắng chắc.
  - Ngoài ra hàm `_score_line` còn kiểm tra `length + total_space < win_len` (dòng 81) để bỏ qua các chuỗi "chết" đã bị kẹp 2 đầu không đủ 5 ô phát triển.

**Câu 6: Trong `evaluate.py` (dòng 91–92), tại sao có dòng `if length + total_space == win_len: open_ends = min(open_ends, 1)`?**
- **Trả lời:** Xét thế cờ `O . X X X . O` (`win_len = 5`): nhìn vào hai ô kề bên thấy cả 2 đầu của `X X X` đều trống, nhưng tổng chiều dài chuỗi + khoảng trống 2 phía chỉ vừa khít `3 + 2 = 5`. Đối thủ chỉ cần đánh chặn **1 đầu bất kỳ** là chuỗi này không bao giờ đủ 5 ô nữa → mức độ nguy hiểm chỉ tương đương chuỗi mở **1 đầu** (`200` điểm), không được chấm điểm như chuỗi mở 2 đầu (`2.000` điểm).

**Câu 7: Tại sao đối thủ Alpha-Beta khi kiểm chứng không thua trên `3×3` lại đặt `max_depth = 9`?**
- **Trả lời:** Bàn cờ $3\times 3$ có tổng cộng 9 ô nên độ sâu tối đa của cây trò chơi là `9`. Đặt `max_depth = 9` bảo đảm Alpha-Beta luôn duyệt chạm tận các trạng thái kết thúc (thắng/hòa/thua) mà không cần cắt ngang bằng hàm heuristic — tức đây là **đối thủ chơi tối ưu tuyệt đối** để kiểm chứng tính chất "không bao giờ thua" của MCTS.

---

### Nhóm B: MCTS-UCT & Cơ sở toán học

**Câu 8: Giải thích ngắn gọn 4 pha của MCTS trong `src/mcts/mcts.py`?**
- **Trả lời:** Lặp `iterations` lần trong `_search()` (dòng 42–52):
  1. **Selection (`_select`):** Từ gốc đi xuống theo `best_child(c)` (UCT cao nhất) cho tới nút lá (chưa mở rộng hết `untried` hoặc nút kết thúc).
  2. **Expansion (`node.expand()`):** Lấy 1 nước chưa thử từ `untried`, tạo 1 nút con mới.
  3. **Simulation (`rollout_fn`):** Từ nút con mới, chạy mô phỏng đến kết thúc hoặc chạm giới hạn bước để nhận kết quả $r \in [0, 1]$ theo góc nhìn `node.player`.
  4. **Backpropagation (`_backpropagate`):** Đi ngược lên gốc, mỗi nút tăng `N += 1`, cộng `W += current_result` (trừ root vì `root.move is None`), rồi **đảo `current_result = 1.0 - current_result`** mỗi lần lên cha.

**Câu 9: Tại sao khi Backpropagation phải đảo `1.0 - result`? Và tại sao ở `root` lại không cộng `W`?**
- **Trả lời:** Xem `src/mcts/mcts.py` (dòng 94–116):
  - Ở `MCTSNode`, thuộc tính `node.player` lưu **người VỪA đánh nước dẫn đến `node`** (chính là `-board.current_player`, dòng 35 của `node.py`). Vì vậy `W / N` tại một nút con đo tỷ lệ thắng của người chơi đã chọn nước đó.
  - Nút cha và nút con là **hai đối thủ xen kẽ nhau**: nước đi tốt cho con (`r = 1.0`) thì với người chơi ở cha là thua (`1.0 - 1.0 = 0.0`). Khi nút cha dùng UCT chọn con, cha muốn con tốt cho *chính phe của cha* ở bước đó — quy ước này khớp 100% khi luôn giữ góc nhìn `node.player` và đảo dấu khi leo 1 tầng.
  - Nút gốc `root` có `move = None` (không có nước đi nào dẫn vào nó), nên chỉ cần `root.N += 1` để làm mẫu số $N_{\text{parent}}$ cho các con ở tầng 1.

**Câu 10: Tại sao nút chưa thử ($N_i = 0$) được gán điểm UCT bằng $+\infty$?**
- **Trả lời:** Nếu chưa thử ($N_i = 0$), phép chia cho `0` trong $\frac{W_i}{N_i}$ và $\sqrt{\frac{\ln N_p}{N_i}}$ không xác định; đồng thời gán $+\infty$ (`float("inf")`, `node.py` dòng 63) ép MCTS phải thử **mỗi nước hợp lệ ít nhất 1 lần** trước khi dùng UCT so sánh, tránh bỏ sót nước hay ngay từ đầu.

**Câu 11: Vì sao phần thưởng MCTS phải nằm trong $[0, 1]$ mà không dùng $\{-1, 0, +1\}$ hoặc điểm `evaluate()` thô?**
- **Trả lời:** Công thức UCB1 bắt nguồn từ **bất đẳng thức Hoeffding** cho các biến ngẫu nhiên bị chặn trong $[0, 1]$ (`e^{-2 N_i \epsilon^2}` chỉ đúng với độ rộng đoạn $b - a = 1$). Khi phần thưởng $\in [0, 1]$, thương $\frac{W_i}{N_i}$ mang đúng nghĩa xác suất/tỷ lệ thắng kỳ vọng, cân xứng thang đo với hằng số $c$ (như $\sqrt{2}$). Nếu dùng điểm thô hàng chục nghìn của `evaluate()`, số hạng $\frac{W_i}{N_i}$ sẽ đè bẹp hoàn toàn số hạng khám phá $c\sqrt{\frac{\ln N_p}{N_i}}$.

**Câu 12: Giải thích ý nghĩa toán học của $\sqrt{\cdot}$ và $\ln N_{\text{parent}}$ trong công thức UCT?**
- **Trả lời:** Trong bài toán Multi-Armed Bandit (Auer et al., 2002), để xác suất ước lượng sai vượt quá $\epsilon$ nhỏ hơn đuôi hội tụ $N_{\text{parent}}^{-4}$ (giúp tổng chuỗi sai số $\sum_{t=1}^\infty t^2 \cdot t^{-4} = \sum t^{-2} = \pi^2/6 < \infty$ và giữ phần dư $\mathcal{O}(1)$), bất đẳng thức Hoeffding cho:
  $$e^{-2 N_i \epsilon^2} = N_{\text{parent}}^{-4} \implies \epsilon = \sqrt{\frac{2\ln N_{\text{parent}}}{N_i}}$$
  - $\ln N_{\text{parent}}$ tăng **dưới tuyến tính** (rất chậm): đảm bảo nhánh ít được thử vẫn tăng dần điểm và được quay lại vô hạn lần, nhưng tốc độ tăng đủ chậm để nhánh tốt áp đảo, đạt regret tối ưu tiệm cận $\mathcal{O}(\ln N)$ (khớp cận dưới Lai–Robbins).
  - $\frac{1}{\sqrt{N_i}}$ thu hẹp khoảng tin cậy tỷ lệ nghịch với căn bậc hai số mẫu khi thăm nhiều hơn.

**Câu 13: Tại sao khi ra quyết định cuối cùng (`get_move`) lại chọn `N` lớn nhất chứ không chọn `W/N` lớn nhất? Và vì sao có tie-break `(ch.N, ch.W)`?**
- **Trả lời:**
  - Chọn theo `W/N` dễ dính nhiễu phương sai cao (ví dụ 1 nước yếu mới thử đúng 1 lần, ăn may thắng rollout → `W/N = 1.000`, trong khi nước mạnh nhất thử 300 lần có `W/N = 0.811`). Vì UCT dồn lượt thăm tiệm cận vào nhánh tối ưu, nút có `N` lớn nhất vừa có khoảng tin cậy hẹp nhất vừa ổn định nhất.
  - Bổ sung tie-break `(ch.N, ch.W)` (`node.py`, dòng 100): khi nhánh nhiều (`b = 44` ở Cờ Tướng) và ngân sách thấp (`50–200` iters), nhiều nút gốc có cùng số lần thăm `N`. Phá hòa theo `W` giúp không bỏ lỡ nước thắng/chiếu bí có cùng `N`.

**Câu 14: Giải thích kết quả thực nghiệm của $c \in \{0.5, 1.0, 1.4, 2.0\}$ và ngưỡng không thua trên `3×3`?**
- **Trả lời:**
  - **Không thua trên `3×3` (`mcts_never_lose_3x3.json`):** Ở `100` iters còn thua `9–11/50` ván trước `Alpha-Beta d=9` vì cây nông bỏ sót bẫy đôi bắt buộc; ở `500` iters giảm còn `2/50` thua; từ **`≥ 1000` iters trở đi (kiểm chứng tới `5000` iters) đạt `0/50` ván thua** (`50` hòa) trước AB tối ưu và `0` thua trước Random.
  - **Ảnh hưởng của $c$ trên `15×15`:** Ở ngân sách thấp (`100–200` iters), `c = 0.5` hội tụ nhanh nhất (`64%` ở 100, **`100%` ở 200**) vì tập trung khai thác sớm thay vì rải lượt thăm khắp ~30 ô trống; ở `500` iters khi đủ ngân sách thì `c = 1.0` và `1.4` đạt **`100% (50/50)`**.

**Câu 15: Tại sao trên `3×3` đấu với Random ở `1000–5000` iterations, MCTS đạt `0` ván thua nhưng tỷ lệ thắng chỉ khoảng `81–89%` chứ không phải `100%`?**
- **Trả lời:** Vì thực nghiệm đổi lượt đi trước luân phiên (50 ván MCTS cầm X đi trước, 50 ván Random cầm X đi trước). Tic-Tac-Toe $3\times 3$ có giá trị lý thuyết là **Hòa** — khi Random đi trước và vô tình bốc trúng chuỗi nước phòng thủ đúng (nhất là nếu MCTS không chủ động đánh bẫy khi đi sau), AI hoàn hảo nhất cũng không thể ép thắng 100%. Do đó tiêu chuẩn đánh giá đúng trên $3\times 3$ là **tỷ lệ không thua 100% (0 losses)**.

**Câu 16: Thứ tự mở rộng nước đi `self.untried.pop()` trong `MCTSNode.expand()` (`src/mcts/node.py`, dòng 108) có gây thiên lệch cho thuật toán không?**
- **Trả lời:** Vì mọi nút con chưa thăm đều nhận `UCT = +∞`, toàn bộ danh sách `untried` của nút cha sẽ lần lượt được mở rộng hết trước khi UCT so sánh bất kỳ nhánh con nào. Do đó khi `iterations > b` (số nước hợp lệ tại gốc), thứ tự `pop()` hầu như không ảnh hưởng tới phân bổ cuối cùng; nó chỉ tạo sai khác nhỏ khi ngân sách cực thấp (`iterations < b`) chưa mở rộng hết tầng 1.

---

### Nhóm C: Rollout Heuristic, Biến thể UCT & Progressive Bias

**Câu 17: Vì sao Rollout Heuristic lại tốt hơn Rollout ngẫu nhiên trên Tic-Tac-Toe, và liên hệ gì với AlphaGo?**
- **Trả lời:** Trên bàn `15×15`, đánh ngẫu nhiên trong 30 bước hiếm khi tạo được 5 quân thẳng hàng nên tín hiệu mô phỏng rất nhiễu. `heuristic_rollout` (`src/mcts/rollout.py`) thêm bộ lọc chiến thuật 1 bước (thắng ngay → đánh; đối thủ sắp thắng → chặn; không clone bàn cờ mà ghi/xóa tạm tại chỗ) giúp nâng tỷ lệ thắng từ `76,0% → 92,0% (+16,0%)` mà độ trễ chỉ tăng `1,52×`. Đây chính là trực giác tiền thân của **Policy Network** (gợi ý nước đi tốt trong rollout/expansion) và **Value Network** (đánh giá thẳng trạng thái thay vì rollout dài) trong AlphaGo/AlphaZero.

**Câu 18: Vì sao trong Bảng 5.4 (`run_root_stats.py`) trên `15×15`, các giá trị `W/N` tại gốc đều xấp xỉ `0.50–0.53`?**
- **Trả lời:** Vì giai đoạn khai cuộc `15×15` còn quá rộng, `random_rollout` bị chặn ở `MAX_ROLLOUT_STEPS = 30` hầu hết đều dừng khi chưa ai tạo được 5 quân thẳng hàng → hàm `_result()` trả về `0.5` (chưa phân thắng bại), khiến trung bình `W/N` dồn sát quanh `0.50`. Nhóm cũng đã ghi rõ trong *Limitations* là có thể cải thiện bằng cách dùng `evaluate()` chuẩn hóa ở điểm cắt `30` bước (và đã áp dụng cách đó sang Cờ Tướng).

**Câu 19: Thực nghiệm bỏ $\sqrt{\cdot}$, bỏ $\ln$ trong công thức UCT cho thấy điều gì?**
- **Trả lời:** Xem `experiments/results/uct_variants.json`:
  - `no_ln` ($\sqrt{N_p / N_i}$) và `linear` ($N_p / N_i$) làm số hạng khám phá tăng theo đa thức của $N_p$ thay vì logarit → UCT cứ mãi đi thăm dò các nhánh yếu mà không chịu khai thác → tỷ lệ không thua trước `AB d=9` trên `3×3` tụt từ `96,0%` xuống `76,0%` và `65,0%`, trên `15×15` tụt từ `52,0%` xuống `34,0%`.
  - `no_sqrt` ($\ln N_p / N_i$) phạt quá nặng nút ít thăm → giảm trên `15×15` xuống `44,0%`.
  - Chứng minh thực nghiệm cả căn bậc hai và $\ln$ trong UCT đều thiết yếu.

**Câu 20: Progressive Bias hoạt động thế nào và có làm mất tính tối ưu tiệm cận của UCT không?**
- **Trả lời:** Công thức (`src/mcts/node.py`, dòng 76–79):
  $$\text{UCT}_{\mathrm{PB}}(i) = \frac{W_i}{N_i} + c\sqrt{\frac{\ln N_{\text{parent}}}{N_i}} + \frac{H_i}{N_i + 1}$$
  với $H_i \in (0, 1)$ tính 1 lần từ hàm `evaluate` qua `tanh` và lưu cache.
  - Khi $N_i$ còn nhỏ, $\frac{H_i}{N_i + 1}$ định hướng cây vào các nước mạnh ngay lập tức (nâng tỷ lệ thắng `15×15` ở `150` iters từ `52,0% → 98,0% (+46,0%)`, lại chạy nhanh hơn `2.709 ms → 2.390 ms` vì thắng sớm).
  - Khi $N_i \to \infty$, $\frac{H_i}{N_i + 1} \to 0$, công thức quay về đúng UCT chuẩn nên **không làm mất tính hội tụ tối ưu tiệm cận**.

---

### Nhóm D: Cờ Tướng & Engine AI (Phần Bonus)

**Câu 21: Bộ sinh nước đi Cờ Tướng đã xử lý các luật đặc biệt nào và kiểm chứng đúng bằng cách nào?**
- **Trả lời:** Cài đặt trong `src/xiangqi/engine.py`:
  - Cản chân Mã (`HORSE_MOVES` kiểm tra ô `leg`), cản mắt Tượng & cấm qua sông (`ELEPHANT_MOVES`), Pháo nhảy qua đúng 1 ngòi để ăn quân (`RAYS` với cờ `jumped`), Tướng và Sĩ không ra khỏi cung (`_palace`), **chống hai Tướng đối mặt** (hàm `king_attacked` kiểm tra cả Xe địch `eR` lẫn Tướng địch `eK` trên tia trực giao không có quân cản).
  - Kiểm chứng bằng **perft** từ thế khai cuộc `START_FEN` trong `tests/test_xiangqi.py`: `depth 1 = 44`, `depth 2 = 1.920`, `depth 3 = 79.666`, `depth 4 = 3.290.240` — khớp tuyệt đối số liệu chuẩn quốc tế của Cờ Tướng.

**Câu 22: `Engine AI` trên Cờ Tướng khác gì với `AlphaBeta` cơ bản trong `src/minimax/`?**
- **Trả lời:** Cả hai đều dựa trên Minimax + cắt tỉa Alpha-Beta, nhưng:
  - `AlphaBetaAgent` (`src/minimax/alpha_beta.py`) là bản thuật toán thuần dùng chung cho cả 2 game (clone bàn cờ mỗi nút, duyệt đến `max_depth` cố định, không sắp xếp nước đi).
  - `Engine AI` (`AI` trong `src/xiangqi/engine.py`, bọc bởi `XiangqiEngineAgent`) là engine chuyên sâu gồm 6 tối ưu: **(1)** Negamax + `make/unmake` tại chỗ cập nhật `score` & Zobrist `hash` trong $O(1)$; **(2)** Iterative Deepening + giới hạn thời gian; **(3)** Zobrist Transposition Table 64-bit (`400k` mục); **(4)** Quiescence Search; **(5)** Move Ordering (`TT move → MVV-LVA → Killer → History`); **(6)** Check Extension. Nhờ vậy ở depth 3 chỉ duyệt `6.221` nút (giảm `92,4%` so với Minimax) và thắng `AlphaBeta d=2` **50–0**.

**Câu 23: Quiescence Search là gì và dùng để giải quyết vấn đề gì?**
- **Trả lời:** Trong cờ chiến thuật, nếu dừng đánh giá cứng tại `depth = 0` đúng lúc đang dở chuỗi đổi quân (ví dụ Xe vừa ăn Tốt nhưng nước ngay sau đối thủ sẽ ăn lại Xe), hàm lượng giá tĩnh sẽ tưởng bên mình lời 1 Tốt — đó là **hiệu ứng chân trời (horizon effect)**. Hàm `_quiesce()` (`src/xiangqi/engine.py`, dòng 391–417) ở nút lá sẽ tiếp tục tìm sâu thêm **chỉ các nước ăn quân** (sắp theo MVV-LVA, có stand-pat `beta` cutoff) cho đến khi bàn cờ "yên tĩnh" rồi mới chấm điểm.

**Câu 24: Zobrist Hashing hoạt động ra sao và lưu những gì trong Transposition Table?**
- **Trả lời:** Sinh sẵn các số ngẫu nhiên 64-bit `ZOBRIST[piece][square]` và `ZOBRIST_SIDE`. Khi `make(move)`, chỉ cần **XOR** (`^`) bỏ quân ở ô cũ, XOR thêm quân ở ô mới, XOR quân bị ăn (nếu có) và XOR `ZOBRIST_SIDE` → tính lại mã băm bàn cờ trong $O(1)$, vừa dùng làm khóa tra bảng băm `self.tt` vừa phát hiện lặp thế cờ 3 lần (`self.rep`). Mỗi mục trong `tt` lưu `(depth, flag, stored_score, best_move)`.

**Câu 25: Giải thích thứ tự sắp xếp nước đi (`_order`) trong `Engine AI`?**
- **Trả lời:** `src/xiangqi/engine.py` (dòng 372–385) xếp theo 4 mức ưu tiên giảm dần:
  1. `tt_move` (`10^7`): nước tốt nhất đã biết từ bảng băm / vòng Iterative Deepening trước.
  2. Nước ăn quân theo **MVV-LVA** (`10^6 + MVV[victim]*16 - ATT[attacker]`): ưu tiên ăn quân lớn bằng quân nhỏ (vd: Tốt ăn Xe).
  3. **Killer moves** (`9×10^5`): tối đa 2 nước không ăn quân gần nhất từng gây beta-cutoff ở cùng độ sâu `ply`.
  4. **History heuristic**: cộng dồn `depth²` cho các nước yên tĩnh hay gây cắt tỉa trong toàn cục tìm kiếm.

**Câu 26: Vì sao khi tích hợp MCTS vào Cờ Tướng phải sửa `MCTSNode._get_heuristic()` và nén điểm rollout vào `[0.05, 0.95]`?**
- **Trả lời:**
  - `MCTSNode._get_heuristic()` trước đây gọi thẳng `evaluate()` của Tic-Tac-Toe (dùng mảng 2D `board.board`) nên crash `AttributeError` khi chạy Progressive Bias trên `XiangqiBoard` → sửa bằng cách gọi `board.evaluate_heuristic(self.player)`.
  - Nếu dùng `0.5 + 0.5 * tanh(diff / 400)` như bản nháp ban đầu, khi dẫn trước 1–2 quân thì `tanh` bão hòa sát `1.0`, khiến MCTS không phân biệt được "lời quân nhưng chưa chiếu bí" với "chiếu bí thật (`1.0`)", dẫn tới câu giờ tới hòa. Nén về `[0.05, 0.95]` (`0.5 + 0.45 * tanh(diff / 1000)`) giữ một khoảng cách an toàn tối thiểu `+0.05` để luôn ưu tiên chiếu hết.

**Câu 27: Tại sao trên Cờ Tướng, `Heuristic Rollout` không vượt trội `Random Rollout` (98% vs 100%, đối đầu thua 17–31) và `MCTS 100 iters` lại thua `Alpha-Beta d=2` (1–49)?**
- **Trả lời (điểm ăn điểm tư duy phản biện):**
  - Ở Caro, `heuristic_rollout` kiểm tra thắng/chặn ngay 1 nước (tín hiệu chính xác 100%).
  - Ở Cờ Tướng, việc đẩy quân tiến lên theo bảng điểm vị trí (PST) hoặc ăn quân mà **không kiểm tra ăn lại nhiều bước (SEE / Quiescence)** tạo ra thiên lệch khiến quân tiến vào ô bị bắt ngược trong rollout, trong khi rollout ngẫu nhiên không bị thiên lệch.
  - Ngoài ra với $b = 44$, `100` vòng lặp chỉ chia được trung bình `~2,3` lượt thăm cho mỗi nước ở gốc — quá nông để phát hiện đòn phối hợp 2 nước của `Alpha-Beta d=2`. Điều này khẳng định thực tế vì sao cờ vua/cờ tướng đòi hỏi Alpha-Beta sâu có Quiescence hoặc mạng neural policy/value học sâu như AlphaZero.

**Câu 28: Trong Transposition Table của `engine.py` (dòng 439–485), 3 cờ `EXACT / LOWER / UPPER` có ý nghĩa gì, và sao phải cộng/trừ `ply` khi lưu `MATE_BOUND`?**
- **Trả lời:**
  - Khi cắt tỉa Alpha-Beta, nếu `best <= alpha0` (tất cả nước đều $\le \alpha_0$, không nâng được alpha) thì giá trị thực chỉ được biết là $\le \text{best}$ → lưu cờ **`UPPER`** (cận trên). Nếu `best >= beta` (gây beta-cutoff) thì giá trị thực $\ge \text{best}$ → lưu cờ **`LOWER`** (cận dưới). Chỉ khi $\alpha_0 < \text{best} < \beta$ mới lưu **`EXACT`**.
  - Với điểm chiếu bí (`-MATE + ply`), giá trị tuyệt đối phụ thuộc khoảng cách tính từ **gốc hiện tại**. Nếu lưu thẳng vào `tt` rồi tra lại ở một nhánh có `ply` khác sẽ bị lệch số nước tới chiếu bí → phải quy đổi về *"khoảng cách tính từ nút hiện tại"* (`stored += ply` khi lưu, `e_score -= ply` khi đọc đối với điểm thắng dương, và ngược lại với điểm thua âm) để luôn ưu tiên chiếu bí **nhanh nhất** (và kéo dài ván khi sắp thua).

**Câu 29: Trong `engine.py` (dòng 424–425), sao trong `_search` kiểm tra lặp thế `rep >= 2` đã trả `0`, còn ngoài bàn cờ thật (`result()`) kiểm tra `rep >= 3`?**
- **Trả lời:** Luật cờ thực tế cần lặp đủ **3 lần** (`rep >= 3`) mới xử hòa, nhưng bên trong cây tìm kiếm của `AI`, chỉ cần thấy thế cờ lặp lại đến **lần thứ 2** (`rep >= 2`) đã có thể cắt nhánh và trả về `0` (hòa) ngay. Mẹo kinh điển này giúp engine đang có lợi thế tránh đi lặp vô nghĩa từ sớm, đồng thời giúp bên đang thua nhận ra khả năng cầu hòa nhanh mà tiết kiệm hàng nghìn nút duyệt.

**Câu 30: Tại sao nhóm thiết kế lớp adapter `XiangqiBoard` (`src/xiangqi/board.py`) bọc `Position` thay vì viết hẳn bộ MCTS/Alpha-Beta riêng cho Cờ Tướng?**
- **Trả lời:** Áp dụng **Adapter Pattern**: `XiangqiBoard` chuẩn hóa các hàm `clone()`, `get_legal_moves()`, `make_move()`, `is_terminal`, `winner`, `current_player` giống hệt `Board` của Tic-Tac-Toe. Nhờ vậy toàn bộ `MinimaxAgent`, `AlphaBetaAgent`, `MCTSAgent` và cả 5 biến thể UCT trong `src/` được **tái sử dụng 100% không trùng lặp code**, chứng minh tính tổng quát độc lập miền bài toán của thuật toán.

---

### Nhóm E: Câu hỏi chỉ dòng code & Yêu cầu "Sửa nóng" tại chỗ

Bảng tra nhanh vị trí nếu giảng viên bảo *"Mở code chỉ chỗ này / Thử sửa chỗ kia chạy lại xem"*:

| Yêu cầu của giảng viên | File cần mở | Dòng & Cách trả lời / sửa |
|---|---|---|
| **Tắt cắt tỉa Alpha-Beta** để biến thành Minimax | [src/minimax/alpha_beta.py](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/src/minimax/alpha_beta.py#L60-L71) | Comment 4 dòng `if alpha >= beta: break` ở dòng 60–61 và 70–71 → số nút `nodes_visited` sẽ bằng đúng `MinimaxAgent`. |
| **Đổi MCTS từ chọn `N` sang `W/N`** | [src/mcts/node.py](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/src/mcts/node.py#L98-L100) | Trong `most_visited_child()`, sửa `key=lambda ch: (ch.N, ch.W)` thành `key=lambda ch: ch.W / ch.N if ch.N > 0 else 0`. |
| **Đổi hằng số $c$ mặc định hoặc công thức UCT** | [src/mcts/node.py](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/src/mcts/node.py#L53-L81) | Hàm `uct_score()` chứa đầy đủ 5 nhánh `standard`, `no_sqrt`, `no_ln`, `linear`, `progressive_bias`. |
| **Tắt Quiescence Search trong Engine AI** | [src/xiangqi/engine.py](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/src/xiangqi/engine.py#L430-L431) | Ở dòng 430–431 (`if depth <= 0: return self._quiesce(...)`), đổi thành `return pos.evaluate()`. |
| **Đổi giới hạn bước rollout** | [src/mcts/rollout.py](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/src/mcts/rollout.py#L13) / [src/xiangqi/rollout.py](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/src/xiangqi/rollout.py#L38) | `MAX_ROLLOUT_STEPS = 30` (Tic-Tac-Toe) hoặc `max_steps = 12` (Cờ Tướng). |
| **Vì sao giao diện không bị đơ khi AI suy nghĩ?** | [ui.py](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/ui.py#L616-L640) | Chạy AI trong `threading.Thread(daemon=True)` trên bản `board.clone()`, cập nhật UI qua `root.after(0, ...)`. Có biến `self._game_id` để nếu người dùng bấm *Ván mới* giữa chừng thì kết quả từ thread cũ sẽ bị bỏ qua (`gid != self._game_id`). |
| **Vì sao thực nghiệm dùng `ProcessPoolExecutor` thay vì `ThreadPoolExecutor`?** | `experiments/run_*.py` | Vì Python có **GIL (Global Interpreter Lock)** khóa mỗi tiến trình chỉ chạy bytecode trên 1 nhân tại một thời điểm; tác vụ tính toán CPU nặng (CPU-bound) như MCTS bắt buộc dùng đa tiến trình (`ProcessPoolExecutor`) mới tận dụng được nhiều nhân CPU. |

---

### Nhóm F: Câu hỏi phản biện & Hạn chế của dự án

**Câu 31: Trong Bảng Cờ Tướng, so sánh Engine AI (`6.221` nút) với Minimax (`81.630` nút) có công bằng không?**
- **Trả lời thẳng thắn:** Không hoàn toàn 1-1 ở khía cạnh thuật toán thuần vì `Engine AI` vừa dùng Iterative Deepening (`1..3`) vừa gọi Quiescence Search ở lá (nên ở depth 1 mới thành `116` nút so với `44` của Minimax). Tuy nhiên chính vì dù cộng thêm chi phí đó mà ở depth 3 tổng nút vẫn chỉ bằng `6.221` (ít hơn cả một nửa so với `14.880` của Alpha-Beta cơ bản), điều đó chứng minh sức mạnh cắt tỉa cực lớn của TT + Move Ordering. So sánh 1-1 thuần túy nằm ở cột `Minimax` (`81.630`) vs `Alpha-Beta` (`14.880`, giảm `81,8%`), dùng chung đúng 1 hàm `material_eval`.

**Câu 32: Tại sao `15×15` chỉ khảo sát tới `500` iterations và Cờ Tướng tới `200` iterations chứ không chạy lên `5000`?**
- **Trả lời:**
  - Ở bàn `3×3`, nhóm đã chạy đủ từ `50` đến **`5000` iterations** (cả bảng khảo sát `c` 100 ván lẫn bảng không thua 50 ván).
  - Trên `15×15` ở `500` iters (`~5,2s/nước`) và Cờ Tướng ở `200` iters (`~0,19s/nước`), MCTS đã đạt tỷ lệ thắng bão hòa **`96–100%`** trước Random rồi. Chạy `5000` iters bằng Python thuần trên `15×15` sẽ mất gần 1 phút mỗi nước đi (hàng chục giờ cho 50 ván) mà thông tin rút ra không đổi, nên việc dừng tại điểm bão hòa là hợp lý (và hướng dẫn môn học cũng cho phép điều chỉnh).

**Câu 33: Hạn chế lớn nhất của hệ thống hiện tại là gì và hướng cải tiến tiếp theo?**
- **Trả lời 4 ý gọn:**
  1. `MCTSAgent` xây lại cây từ đầu ở mỗi lượt đi → có thể nâng cấp **Tree Reuse** (giữ lại cây con ứng với nước vừa đi của đối thủ).
  2. Rollout bị cắt trên `15×15` đang trả `0.5` → có thể thay bằng điểm `evaluate()` chuẩn hóa như cách đã làm trên Cờ Tướng.
  3. Alpha-Beta cơ bản ở `15×15` chưa có move ordering và `evaluate()` chưa bắt riêng thế cờ đôi giao nhau.
  4. Cờ Tướng đang xử lý lặp thế cờ 3 lần là hòa (chưa phân biệt luật chiếu trường / đuổi quân liên tục thua trong thi đấu), và chưa có sách khai cuộc / tàn cuộc.

---

## Phần 4: Checklist 5 phút trước khi vào phòng vấn đáp

- [ ] Mở sẵn 3 file PDF ở các tab riêng để chiếu nhanh khi cần: [slides.pdf](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/slides/slides.pdf), [report.pdf](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/report/report.pdf), [report_vi.pdf](file:///c:/Users/Acer/Documents/GitHub/btl-ttnt/report/report_vi.pdf).
- [ ] Mở sẵn thư mục dự án trong VS Code và chạy sẵn terminal kiểm tra 1 lần:
  ```bash
  python tests/test_ttt.py
  python tests/test_xiangqi.py
  python ui.py
  ```
- [ ] Thống nhất vai trò trình bày: **Minh** phụ trách toàn bộ phần Tic-Tac-Toe / Gomoku, toán học UCT & Progressive Bias, thực nghiệm Tic-Tac-Toe, giao diện `ui.py` / `main.py`, tích hợp hệ thống & báo cáo/slide; **Bảo** phụ trách phần mở rộng Cờ Tướng (`src/xiangqi/`, luật `perft`, `Engine AI`, `test_xiangqi.py`) và thực nghiệm Cờ Tướng (`run_xiangqi_experiment.py`).
