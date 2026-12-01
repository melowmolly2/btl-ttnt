# [Bonus] Cờ tướng với AI (Minimax / Alpha-Beta)

Phần bonus của BTL Trí tuệ nhân tạo: áp dụng Minimax + Alpha-Beta cho trò **cờ tướng (Xiangqi)**, phức tạp hơn Tic-Tac-Toe nhiều. Viết bằng Python thuần, **không cần cài thư viện nào**.

## Chạy thử

Cần Python 3.8+. Chạy từ thư mục `bonus/xiangqi/`:

```bash
cd bonus/xiangqi
python gui.py          # giao diện đồ họa (tkinter)
python cli.py          # chơi trong terminal (nhập nước đi kiểu h2e2)
python test_engine.py  # chạy test (thêm "full" để chạy perft độ sâu 4)
```

Trong `gui.py`: click quân của bạn → các ô đi được hiện chấm xanh → click ô đích.
Có chọn mức độ (Dễ / Vừa / Khó), cầm Đỏ hoặc Đen, "Đi lại" (undo), "Ván mới".

> Nếu chữ Hán không hiện đúng trên máy bạn, bỏ tick **Chữ Hán** để hiện chữ cái (K, A, B, N, R, C, P).
> Nếu máy không có `tkinter` (một số bản Linux): `sudo apt install python3-tk`, hoặc dùng `cli.py`.

## Cấu trúc

| File | Nội dung |
|---|---|
| `engine.py` | Luật cờ tướng + thuật toán AI |
| `gui.py` | Giao diện tkinter (AI chạy thread riêng nên không bị đơ) |
| `cli.py` | Chơi trong terminal |
| `test_engine.py` | Test luật + perft |

## Thuật toán AI

- **Negamax + cắt tỉa Alpha-Beta**: biến thể gọn của Minimax cho trò chơi 2 người tổng bằng 0.
- **Iterative deepening**: tìm sâu dần 1, 2, 3, … đến khi hết độ sâu hoặc hết thời gian; luôn có sẵn nước tốt nhất của vòng trước.
- **Transposition table** (Zobrist hashing): lưu kết quả các thế cờ đã xét để khỏi tính lại.
- **Quiescence search**: ở "lá" chỉ xét tiếp các nước ăn quân, tránh đánh giá sai giữa chừng một chuỗi ăn quân (horizon effect).
- **Move ordering**: nước từ bảng băm → ăn quân (MVV-LVA) → killer move → history heuristic. Sắp xếp tốt giúp Alpha-Beta cắt được nhiều hơn.
- **Check extension**: bị chiếu thì search thêm 1 tầng.
- **Hàm đánh giá**: giá trị quân (Xe 900, Pháo 450, Mã 400, Sĩ/Tượng 200, Tốt 100) + điểm vị trí (tốt qua sông mạnh hơn, mã/pháo đứng giữa tốt hơn…).

Bộ sinh nước đi đã được kiểm tra bằng **perft** từ thế khai cuộc: 44 / 1.920 / 79.666 / 3.290.240 nước ở độ sâu 1–4 (khớp số liệu chuẩn), bao gồm luật cản mã, cản tượng, pháo nhảy ngòi, và **hai tướng không được đối mặt**.

## Hạn chế (có thể ghi vào phần hướng phát triển của báo cáo)

- Luật **chiếu liên tục / đuổi liên tục** của cờ tướng thật chưa làm đầy đủ: ở đây lặp thế 3 lần = hòa.
- Chưa có sách khai cuộc (opening book) và tàn cuộc.
- Hàm đánh giá còn đơn giản (chưa tính an toàn của tướng, cơ động quân…).
- Viết bằng Python nên chậm hơn engine C++; mức "Khó" dùng giới hạn thời gian ~6s/nước.

Hướng cải tiến: null-move pruning, late move reductions, aspiration windows, học trọng số hàm đánh giá, hoặc viết lại phần search bằng C/Rust.

## Đưa lên GitHub

Đặt vào thư mục `bonus/xiangqi/` của repo (không đè README gốc):

```bash
git clone https://github.com/melowmolly2/btl-ttnt.git
cd btl-ttnt
mkdir -p bonus/xiangqi
# chép engine.py gui.py cli.py test_engine.py README.md vào bonus/xiangqi/
git add bonus
git commit -m "Bonus: AI co tuong (alpha-beta)"
git push origin main
```

Upload trên web: **Add file → Upload files**, kéo cả thư mục `bonus` vào (máy tính) rồi Commit changes.
